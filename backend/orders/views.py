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


def _serialize(doc):
    if not doc:
        return None
    out = dict(doc)
    out["id"] = str(out.pop("_id"))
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


def _monthly_date_filter(docs):
    today = datetime.utcnow().date()
    return [d for d in docs if (_parse_iso_date(d.get("order_date")) and _parse_iso_date(d.get("order_date")).month == today.month and _parse_iso_date(d.get("order_date")).year == today.year)]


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
            query["status"] = status_filter
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        if start_date or end_date:
            date_q = {}
            if start_date:
                date_q["$gte"] = start_date
            if end_date:
                date_q["$lte"] = end_date
            query["order_date"] = date_q
        search = request.query_params.get("search")
        if search and self.search_fields:
            query["$or"] = [{field: {"$regex": search, "$options": "i"}} for field in self.search_fields]
        return query

    def list(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [_serialize(d) for d in collection.find(self._query(request)).sort("created_at", -1)]
        return Response(docs)

    def retrieve(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        doc_id = _to_object_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        doc = collection.find_one({"_id": doc_id})
        if not doc:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize(doc))

    def create(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        serializer = self.get_create_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        data["status"] = data.get("status", "pending")
        data["created_at"] = _now()
        data["updated_at"] = data["created_at"]
        data["items"] = data.get("items", [])
        if "order_number" not in data or not data["order_number"]:
            data["order_number"] = self._generate_order_number()
        result = collection.insert_one(data)
        return Response(_serialize(collection.find_one({"_id": result.inserted_id})), status=status.HTTP_201_CREATED)

    def update(self, request, pk=None):
        return self._update_common(request, pk, partial=False)

    def partial_update(self, request, pk=None):
        return self._update_common(request, pk, partial=True)

    def _update_common(self, request, pk, partial):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        doc_id = _to_object_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        serializer = self.get_create_serializer(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        changes = dict(serializer.validated_data)
        changes["updated_at"] = _now()
        updated = collection.find_one_and_update(
            {"_id": doc_id},
            {"$set": changes},
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize(updated))

    def destroy(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        doc_id = _to_object_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        result = collection.delete_one({"_id": doc_id})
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
        doc_id = _to_object_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        order = collection.find_one({"_id": doc_id})
        if not order:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        current = order.get("status")
        if disallow and current in disallow:
            return Response({"error": "Invalid status transition"}, status=status.HTTP_400_BAD_REQUEST)
        if required_status and current != required_status:
            return Response({"error": "Invalid status transition"}, status=status.HTTP_400_BAD_REQUEST)
        updated = collection.find_one_and_update(
            {"_id": doc_id},
            {"$set": {"status": new_status, timestamp_field: _now(), "updated_at": _now()}},
            return_document=ReturnDocument.AFTER,
        )
        return Response(_serialize(updated))

    @action(detail=False, methods=["get"])
    def analytics(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = list(collection.find(self._query(request)))
        total_orders = len(docs)
        pending_orders = sum(1 for d in docs if d.get("status") == "pending")
        approved_orders = sum(1 for d in docs if d.get("status") == "approved")
        delivered_orders = sum(1 for d in docs if d.get("status") == "delivered")
        cancelled_orders = sum(1 for d in docs if d.get("status") == "cancelled")
        total_value = sum(_amount(d.get("total_amount")) for d in docs)
        avg_order_value = (total_value / total_orders) if total_orders else 0
        month_docs = _monthly_date_filter(docs)
        monthly_value = sum(_amount(d.get("total_amount")) for d in month_docs)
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
        doc_id = _to_object_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        order = collection.find_one({"_id": doc_id})
        if not order:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        current = order.get("status")
        if disallow and current in disallow:
            return Response({"error": "Invalid status transition"}, status=status.HTTP_400_BAD_REQUEST)
        if required_status and current != required_status:
            return Response({"error": "Invalid status transition"}, status=status.HTTP_400_BAD_REQUEST)
        updated = collection.find_one_and_update(
            {"_id": doc_id},
            {"$set": {"status": new_status, timestamp_field: _now(), "updated_at": _now()}},
            return_document=ReturnDocument.AFTER,
        )
        return Response(_serialize(updated))

    @action(detail=False, methods=["get"])
    def analytics(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = list(collection.find(self._query(request)))
        total_orders = len(docs)
        pending_orders = sum(1 for d in docs if d.get("status") == "pending")
        confirmed_orders = sum(1 for d in docs if d.get("status") == "confirmed")
        shipped_orders = sum(1 for d in docs if d.get("status") == "shipped")
        delivered_orders = sum(1 for d in docs if d.get("status") == "delivered")
        cancelled_orders = sum(1 for d in docs if d.get("status") == "cancelled")
        total_revenue = sum(_amount(d.get("total_amount")) for d in docs)
        avg_order_value = (total_revenue / total_orders) if total_orders else 0
        month_docs = _monthly_date_filter(docs)
        monthly_revenue = sum(_amount(d.get("total_amount")) for d in month_docs)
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
        docs = list(
            collection.find(
                {
                    "status": {"$in": ["confirmed", "shipped", "delivered"]},
                    "order_date": {"$gte": start_date.isoformat(), "$lte": end_date.isoformat()},
                }
            )
        )
        daily_data = []
        current = start_date
        while current <= end_date:
            day_iso = current.isoformat()
            day_orders = [d for d in docs if d.get("order_date") == day_iso]
            daily_data.append(
                {
                    "date": day_iso,
                    "revenue": round(sum(_amount(d.get("total_amount")) for d in day_orders), 2),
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
