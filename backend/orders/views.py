from datetime import datetime, timedelta

from bson import ObjectId
from pymongo import ReturnDocument
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view

from api.mongo import get_db
from .serializers import (
    PurchaseOrderCreateSerializer,
    PurchaseOrderSerializer,
    SalesOrderCreateSerializer,
    SalesOrderSerializer,
)


def _db():
    return get_db()


def _now():
    return datetime.utcnow().isoformat()


def _to_object_id(value):
    try:
        return ObjectId(str(value))
    except Exception:
        return None


def _lookup_query(value):
    raw = str(value)
    clauses = [{"id": raw}, {"external_id": raw}, {"_id": raw}]
    oid = _to_object_id(raw)
    if oid is not None:
        clauses.append({"_id": oid})
    return {"$or": clauses}


def _normalize_po_status(value):
    status = str(value or "").strip().lower()
    mapping = {
        "pending": "pending",
        "submitted": "pending",
        "draft": "pending",
        "approved": "approved",
        "confirmed": "approved",
        "partially_received": "approved",
        "delivered": "delivered",
        "received": "delivered",
        "cancelled": "cancelled",
    }
    return mapping.get(status, "pending")


def _normalize_so_status(value):
    status = str(value or "").strip().lower()
    mapping = {
        "pending": "pending",
        "submitted": "pending",
        "draft": "pending",
        "confirmed": "confirmed",
        "shipped": "shipped",
        "delivered": "delivered",
        "invoiced": "delivered",
        "cancelled": "cancelled",
    }
    return mapping.get(status, "pending")


def _date_only(value):
    parsed = _parse_iso_date(value)
    return parsed.isoformat() if parsed else None


def _serialize(doc, collection_name):
    if not doc:
        return None
    out = dict(doc)
    mongo_id = out.pop("_id", None)
    out["id"] = str(out.get("id") or out.get("external_id") or mongo_id or "")

    if collection_name == "purchase_orders":
        normalized_status = _normalize_po_status(out.get("status"))
        out["status"] = normalized_status.upper()
        out["status_code"] = normalized_status
        out["total_amount"] = _amount(out.get("total_amount", out.get("total")))
        out.setdefault("total", out["total_amount"])
        out["order_date"] = out.get("order_date") or _date_only(out.get("created_at")) or ""
        out["delivery_date"] = (
            out.get("delivery_date")
            or _date_only(out.get("expected_receipt_at"))
            or _date_only(out.get("promised_date"))
            or ""
        )
        out["supplier_name"] = out.get("supplier_name") or out.get("supplier") or out.get("supplier_id", "")
        out["supplier"] = out["supplier_name"]
        out["created_date"] = out.get("created_at")
        out = _strip_legacy_line_item_fields(out)

    if collection_name == "sales_orders":
        normalized_status = _normalize_so_status(out.get("status"))
        out["status"] = normalized_status.upper()
        out["status_code"] = normalized_status
        out["total_amount"] = _amount(out.get("total_amount", out.get("total")))
        out.setdefault("total", out["total_amount"])
        out["order_date"] = out.get("order_date") or _date_only(out.get("created_at")) or ""
        out["delivery_date"] = (
            out.get("delivery_date")
            or _date_only(out.get("promised_ship_at"))
            or _date_only(out.get("promised_date"))
            or ""
        )
        out["customer_name"] = out.get("customer_name") or out.get("customer") or out.get("customer_id", "")
        out["customer"] = out["customer_name"]
        out["created_date"] = out.get("created_at")
        out = _strip_legacy_line_item_fields(out)

    return out


def _parse_iso_date(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except Exception:
        return None


def _amount(value):
    try:
        return float(value or 0)
    except Exception:
        return 0.0


def _is_blank(value):
    return value is None or (isinstance(value, str) and value.strip() == "")


def _strip_legacy_line_item_fields(out):
    # Keep order API payload aligned with CSV order-level schema.
    if _is_blank(out.get("item_id")):
        out.pop("item_id", None)
    if out.get("quantity") in (None, "", 0, 0.0):
        out.pop("quantity", None)
    if out.get("unit_price") in (None, "", 0, 0.0):
        out.pop("unit_price", None)
    if _is_blank(out.get("promised_date")):
        out.pop("promised_date", None)
    return out


def _monthly_date_filter(docs):
    today = datetime.utcnow().date()
    filtered = []
    for d in docs:
        dt = _parse_iso_date(d.get("order_date") or d.get("created_at"))
        if dt and dt.month == today.month and dt.year == today.year:
            filtered.append(d)
    return filtered


class BaseOrderViewSet(viewsets.ViewSet):
    collection_name = ""
    search_fields = []

    def _collection(self):
        db = _db()
        if db is None:
            return None
        return db[self.collection_name]

    def _query(self, request):
        query = {}
        status_filter = request.query_params.get("status")
        if status_filter:
            normalized = str(status_filter).lower()
            if self.collection_name == "purchase_orders":
                aliases = {
                    "pending": ["pending", "submitted", "draft"],
                    "approved": ["approved", "confirmed", "partially_received"],
                    "delivered": ["delivered", "received"],
                    "cancelled": ["cancelled"],
                }
                query["status"] = {"$in": aliases.get(normalized, [normalized])}
            elif self.collection_name == "sales_orders":
                aliases = {
                    "pending": ["pending", "submitted", "draft"],
                    "confirmed": ["confirmed"],
                    "shipped": ["shipped"],
                    "delivered": ["delivered", "invoiced"],
                    "cancelled": ["cancelled"],
                }
                query["status"] = {"$in": aliases.get(normalized, [normalized])}
            else:
                query["status"] = normalized
        search = request.query_params.get("search")
        if search and self.search_fields:
            query["$or"] = [{field: {"$regex": search, "$options": "i"}} for field in self.search_fields]
        return query

    def list(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [_serialize(d, self.collection_name) for d in collection.find(self._query(request)).sort("created_at", -1)]
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        start_dt = _parse_iso_date(start_date) if start_date else None
        end_dt = _parse_iso_date(end_date) if end_date else None
        if start_date or end_date:
            filtered = []
            for d in docs:
                order_date = _parse_iso_date(d.get("order_date"))
                if not order_date:
                    continue
                if start_dt and order_date < start_dt:
                    continue
                if end_dt and order_date > end_dt:
                    continue
                filtered.append(d)
            docs = filtered
        return Response(docs)

    def retrieve(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        if not pk:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        doc = collection.find_one(_lookup_query(pk))
        if not doc:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize(doc, self.collection_name))

    def create(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        payload = dict(request.data)
        for field in ("item_id", "promised_date"):
            if _is_blank(payload.get(field)):
                payload.pop(field, None)
        if payload.get("quantity") in ("", None, 0, 0.0):
            payload.pop("quantity", None)
        if payload.get("unit_price") in ("", None, 0, 0.0):
            payload.pop("unit_price", None)
        if "status" in payload:
            payload["status"] = str(payload["status"]).lower()
        if "total" in payload and "total_amount" not in payload:
            payload["total_amount"] = payload["total"]
        if "created_date" in payload and "order_date" not in payload:
            payload["order_date"] = payload["created_date"]
        if "promised_date" in payload and "delivery_date" not in payload:
            payload["delivery_date"] = _date_only(payload["promised_date"]) or payload["promised_date"]
        if "promised_ship_at" in payload and "delivery_date" not in payload:
            payload["delivery_date"] = _date_only(payload["promised_ship_at"]) or payload["promised_ship_at"]

        serializer = self.get_create_serializer(data=payload)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        data["status"] = str(data.get("status", "pending")).lower()
        data["created_at"] = _now()
        data["updated_at"] = data["created_at"]
        data["items"] = data.get("items", [])
        if data.get("product_id") and not data.get("item_id"):
            data["item_id"] = data.get("product_id")
        if data.get("unit_cost") is not None and data.get("unit_price") is None:
            data["unit_price"] = _amount(data.get("unit_cost"))
        if data.get("subtotal") is None and data.get("quantity") is not None and data.get("unit_cost") is not None:
            data["subtotal"] = round(_amount(data.get("quantity")) * _amount(data.get("unit_cost")), 2)
        data["total"] = _amount(data.get("total_amount", data.get("total")))
        data["order_date"] = data.get("order_date") or _date_only(data["created_at"])
        if "order_number" not in data or not data["order_number"]:
            data["order_number"] = self._generate_order_number()
        result = collection.insert_one(data)
        return Response(
            _serialize(collection.find_one({"_id": result.inserted_id}), self.collection_name),
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, pk=None):
        return self._update_common(request, pk, partial=False)

    def partial_update(self, request, pk=None):
        return self._update_common(request, pk, partial=True)

    def _update_common(self, request, pk, partial):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        if not pk:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        payload = dict(request.data)
        for field in ("item_id", "promised_date"):
            if _is_blank(payload.get(field)):
                payload.pop(field, None)
        if payload.get("quantity") in ("", None, 0, 0.0):
            payload.pop("quantity", None)
        if payload.get("unit_price") in ("", None, 0, 0.0):
            payload.pop("unit_price", None)
        if "status" in payload:
            payload["status"] = str(payload["status"]).lower()
        if "total" in payload and "total_amount" not in payload:
            payload["total_amount"] = payload["total"]
        serializer = self.get_create_serializer(data=payload, partial=partial)
        serializer.is_valid(raise_exception=True)
        changes = dict(serializer.validated_data)
        if "status" in changes:
            changes["status"] = str(changes["status"]).lower()
        if changes.get("product_id") and not changes.get("item_id"):
            changes["item_id"] = changes.get("product_id")
        if changes.get("unit_cost") is not None and changes.get("unit_price") is None:
            changes["unit_price"] = _amount(changes.get("unit_cost"))
        if changes.get("subtotal") is None and changes.get("quantity") is not None and changes.get("unit_cost") is not None:
            changes["subtotal"] = round(_amount(changes.get("quantity")) * _amount(changes.get("unit_cost")), 2)
        if "total_amount" in changes:
            changes["total"] = _amount(changes.get("total_amount"))
        changes["updated_at"] = _now()
        updated = collection.find_one_and_update(
            _lookup_query(pk),
            {"$set": changes},
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize(updated, self.collection_name))

    def destroy(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        if not pk:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        result = collection.delete_one(_lookup_query(pk))
        if result.deleted_count == 0:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def _generate_order_number(self):
        prefix = self.collection_name[:2].upper()
        return f"{prefix}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"

    def get_create_serializer(self, *args, **kwargs):
        raise NotImplementedError


@extend_schema_view(
    list=extend_schema(tags=['Orders']),
    create=extend_schema(tags=['Orders']),
    retrieve=extend_schema(tags=['Orders']),
    update=extend_schema(tags=['Orders']),
    partial_update=extend_schema(tags=['Orders']),
    destroy=extend_schema(tags=['Orders']),
)
class PurchaseOrderViewSet(BaseOrderViewSet):
    collection_name = "purchase_orders"
    search_fields = ["order_number", "supplier_name", "description", "notes"]

    def get_create_serializer(self, *args, **kwargs):
        return PurchaseOrderCreateSerializer(*args, **kwargs)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        return self._set_status(pk, "pending", "approved", "approved_at")

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        return self._set_status(pk, None, "cancelled", "cancelled_at", disallow=["delivered", "cancelled"])

    @action(detail=True, methods=["post"])
    def mark_delivered(self, request, pk=None):
        return self._set_status(pk, "approved", "delivered", "delivered_at")

    def _set_status(self, pk, required_status, new_status, timestamp_field, disallow=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        if not pk:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        order = collection.find_one(_lookup_query(pk))
        if not order:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        current = _normalize_po_status(order.get("status"))
        if disallow and current in disallow:
            return Response({"error": "Invalid status transition"}, status=status.HTTP_400_BAD_REQUEST)
        if required_status and current != required_status:
            return Response({"error": "Invalid status transition"}, status=status.HTTP_400_BAD_REQUEST)
        updated = collection.find_one_and_update(
            _lookup_query(pk),
            {"$set": {"status": new_status, timestamp_field: _now(), "updated_at": _now()}},
            return_document=ReturnDocument.AFTER,
        )
        return Response(_serialize(updated, self.collection_name))

    @action(detail=False, methods=["get"])
    def analytics(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = list(collection.find(self._query(request)))
        total_orders = len(docs)
        pending_orders = sum(1 for d in docs if _normalize_po_status(d.get("status")) == "pending")
        approved_orders = sum(1 for d in docs if _normalize_po_status(d.get("status")) == "approved")
        delivered_orders = sum(1 for d in docs if _normalize_po_status(d.get("status")) == "delivered")
        cancelled_orders = sum(1 for d in docs if _normalize_po_status(d.get("status")) == "cancelled")
        total_value = sum(_amount(d.get("total_amount", d.get("total"))) for d in docs)
        avg_order_value = (total_value / total_orders) if total_orders else 0
        month_docs = _monthly_date_filter(docs)
        monthly_value = sum(_amount(d.get("total_amount", d.get("total"))) for d in month_docs)
        return Response(
            {
                "total_orders": total_orders,
                "pending_orders": pending_orders,
                "approved_orders": approved_orders,
                "delivered_orders": delivered_orders,
                "cancelled_orders": cancelled_orders,
                "total_value": round(total_value, 2),
                "average_order_value": round(avg_order_value, 2),
                "monthly_value": round(monthly_value, 2),
                "monthly_orders": len(month_docs),
            }
        )


@extend_schema_view(
    list=extend_schema(tags=['Orders']),
    create=extend_schema(tags=['Orders']),
    retrieve=extend_schema(tags=['Orders']),
    update=extend_schema(tags=['Orders']),
    partial_update=extend_schema(tags=['Orders']),
    destroy=extend_schema(tags=['Orders']),
)
class SalesOrderViewSet(BaseOrderViewSet):
    collection_name = "sales_orders"
    search_fields = ["order_number", "customer_name", "description", "notes"]

    def get_create_serializer(self, *args, **kwargs):
        return SalesOrderCreateSerializer(*args, **kwargs)

    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):
        return self._set_status(pk, "pending", "confirmed", "confirmed_at")

    @action(detail=True, methods=["post"])
    def ship(self, request, pk=None):
        return self._set_status(pk, "confirmed", "shipped", "shipped_at")

    @action(detail=True, methods=["post"])
    def deliver(self, request, pk=None):
        return self._set_status(pk, "shipped", "delivered", "delivered_at")

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        return self._set_status(pk, None, "cancelled", "cancelled_at", disallow=["delivered", "cancelled"])

    def _set_status(self, pk, required_status, new_status, timestamp_field, disallow=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        if not pk:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        order = collection.find_one(_lookup_query(pk))
        if not order:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        current = _normalize_so_status(order.get("status"))
        if disallow and current in disallow:
            return Response({"error": "Invalid status transition"}, status=status.HTTP_400_BAD_REQUEST)
        if required_status and current != required_status:
            return Response({"error": "Invalid status transition"}, status=status.HTTP_400_BAD_REQUEST)
        updated = collection.find_one_and_update(
            _lookup_query(pk),
            {"$set": {"status": new_status, timestamp_field: _now(), "updated_at": _now()}},
            return_document=ReturnDocument.AFTER,
        )
        return Response(_serialize(updated, self.collection_name))

    @action(detail=False, methods=["get"])
    def analytics(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = list(collection.find(self._query(request)))
        total_orders = len(docs)
        pending_orders = sum(1 for d in docs if _normalize_so_status(d.get("status")) == "pending")
        confirmed_orders = sum(1 for d in docs if _normalize_so_status(d.get("status")) == "confirmed")
        shipped_orders = sum(1 for d in docs if _normalize_so_status(d.get("status")) == "shipped")
        delivered_orders = sum(1 for d in docs if _normalize_so_status(d.get("status")) == "delivered")
        cancelled_orders = sum(1 for d in docs if _normalize_so_status(d.get("status")) == "cancelled")
        total_revenue = sum(_amount(d.get("total_amount", d.get("total"))) for d in docs)
        avg_order_value = (total_revenue / total_orders) if total_orders else 0
        month_docs = _monthly_date_filter(docs)
        monthly_revenue = sum(_amount(d.get("total_amount", d.get("total"))) for d in month_docs)
        return Response(
            {
                "total_orders": total_orders,
                "pending_orders": pending_orders,
                "confirmed_orders": confirmed_orders,
                "shipped_orders": shipped_orders,
                "delivered_orders": delivered_orders,
                "cancelled_orders": cancelled_orders,
                "total_revenue": round(total_revenue, 2),
                "average_order_value": round(avg_order_value, 2),
                "monthly_revenue": round(monthly_revenue, 2),
                "monthly_orders": len(month_docs),
            }
        )

    @action(detail=False, methods=["get"])
    def revenue_trends(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        days = int(request.query_params.get("days", 30))
        end_date = datetime.utcnow().date()
        start_date = end_date - timedelta(days=days)
        docs = list(collection.find())
        normalized_docs = []
        for raw in docs:
            nd = _serialize(raw, self.collection_name)
            order_dt = _parse_iso_date(nd.get("order_date"))
            if not order_dt:
                continue
            if not (start_date <= order_dt <= end_date):
                continue
            if nd.get("status") not in {"CONFIRMED", "SHIPPED", "DELIVERED"}:
                continue
            normalized_docs.append(nd)
        daily_data = []
        current = start_date
        while current <= end_date:
            day_iso = current.isoformat()
            day_orders = [d for d in normalized_docs if d.get("order_date") == day_iso]
            daily_data.append(
                {
                    "date": day_iso,
                    "revenue": round(sum(_amount(d.get("total_amount", d.get("total"))) for d in day_orders), 2),
                    "orders": len(day_orders),
                }
            )
            current += timedelta(days=1)
        return Response(
            {
                "period_days": days,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "daily_data": daily_data,
            }
        )
