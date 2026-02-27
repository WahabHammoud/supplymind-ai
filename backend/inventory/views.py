from datetime import datetime

from bson import ObjectId
from pymongo import ReturnDocument
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view

from api.mongo import get_db
from .serializers import (
    InventoryItemSerializer,
    ProductCategorySerializer,
    ProductSerializer,
    ProductVariantSerializer,
    StockAlertSerializer,
    StockMovementSerializer,
    SupplierSerializer,
    WarehouseSerializer,
)


def _db():
    return get_db()


def _to_doc_id(value):
    return str(value) if value else None


def _to_object_id(value):
    try:
        return ObjectId(str(value))
    except Exception:
        return None


def _safe_int(value, default=0):
    try:
        return int(value)
    except Exception:
        return default


def _safe_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default


def _warehouse_bits(location):
    raw = str(location or "").strip()
    if not raw:
        return {"warehouse_id": "", "warehouse_name": "", "spot": ""}
    if " - " in raw:
        warehouse_name, spot = raw.split(" - ", 1)
    else:
        warehouse_name, spot = raw, ""
    warehouse_name = warehouse_name.strip()
    return {
        "warehouse_id": warehouse_name.lower().replace(" ", "-"),
        "warehouse_name": warehouse_name,
        "spot": spot.strip(),
    }


def _id_filters(doc_id):
    filters = [{"id": doc_id}, {"external_id": doc_id}, {"_id": doc_id}]
    oid = _to_object_id(doc_id)
    if oid is not None:
        filters.append({"_id": oid})
    return filters


def _normalize_product(out):
    if "price" not in out:
        out["price"] = _safe_float(out.get("base_price", 0))
    if "base_price" not in out:
        out["base_price"] = _safe_float(out.get("price", 0))
    return out


def _normalize_supplier(out):
    if "is_active" not in out:
        out["is_active"] = True
    out.setdefault("contact_person", "")
    return out


def _normalize_inventory_item(out):
    # Legacy CSV schema support (quantity_on_hand/reorder_point/location/name/sku)
    if "product_id" not in out:
        out["product_id"] = str(out.get("id", ""))
    if "product_name" not in out:
        out["product_name"] = out.get("name", "")
    if "product_sku" not in out:
        out["product_sku"] = out.get("sku", "")
    if "quantity" not in out:
        out["quantity"] = _safe_int(out.get("quantity_on_hand", 0))
    if "minimum_stock_level" not in out:
        out["minimum_stock_level"] = _safe_int(out.get("reorder_point", 0))
    if "reorder_point" not in out:
        out["reorder_point"] = _safe_int(out.get("minimum_stock_level", 0))
    if "maximum_stock_level" not in out:
        reorder_point = _safe_int(out.get("reorder_point", 0))
        reorder_qty = _safe_int(out.get("reorder_quantity", 0))
        out["maximum_stock_level"] = reorder_point + reorder_qty
    if "location_in_warehouse" not in out or "warehouse_id" not in out or "warehouse_name" not in out:
        bits = _warehouse_bits(out.get("location", ""))
        out.setdefault("warehouse_id", bits["warehouse_id"])
        out.setdefault("warehouse_name", bits["warehouse_name"])
        out.setdefault("location_in_warehouse", bits["spot"])
    if "is_tracked" not in out:
        out["is_tracked"] = True
    return out


def _serialize_doc(doc):
    if not doc:
        return doc
    out = dict(doc)
    mongo_id = out.pop("_id", None)
    out["id"] = str(out.get("id") or out.get("external_id") or mongo_id or "")

    if "sku" in out and ("base_price" in out or "price" in out):
        out = _normalize_product(out)
    elif "quantity_on_hand" in out or "quantity" in out and ("reorder_point" in out or "minimum_stock_level" in out):
        out = _normalize_inventory_item(out)
    elif "name" in out and (
        "country" in out or "quality_rating" in out or "lead_time_days" in out or "contact_person" in out
    ):
        out = _normalize_supplier(out)

    return out


def _now():
    return datetime.utcnow().isoformat()


class BaseMongoViewSet(viewsets.ViewSet):
    collection_name = ""
    serializer_class = None
    search_fields = []
    allowed_filters = []
    ordering_field = "created_at"

    def _collection(self):
        db = _db()
        if db is None:
            return None
        return db[self.collection_name]

    def _build_query(self, request):
        query = {}
        q = request.query_params.get("q") or request.query_params.get("search")
        if q and self.search_fields:
            query["$or"] = [{field: {"$regex": q, "$options": "i"}} for field in self.search_fields]
        for field in self.allowed_filters:
            value = request.query_params.get(field)
            if value is not None and value != "":
                if value.lower() in {"true", "false"}:
                    query[field] = value.lower() == "true"
                    continue
                query[field] = value
        return query

    def list(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [
            _serialize_doc(doc)
            for doc in collection.find(self._build_query(request)).sort(self.ordering_field, -1)
        ]
        return Response(docs)

    def create(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        doc = dict(serializer.validated_data)
        if "price" in doc and "base_price" not in doc:
            doc["base_price"] = doc["price"]
        doc["created_at"] = _now()
        doc["updated_at"] = doc["created_at"]
        result = collection.insert_one(doc)
        created = collection.find_one({"_id": result.inserted_id})
        return Response(_serialize_doc(created), status=status.HTTP_201_CREATED)

    def retrieve(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        doc_id = _to_doc_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        doc = collection.find_one({"$or": _id_filters(doc_id)})
        if not doc:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize_doc(doc))

    def update(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        doc_id = _to_doc_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        serializer = self.serializer_class(data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        update_doc = dict(serializer.validated_data)
        if "price" in update_doc and "base_price" not in update_doc:
            update_doc["base_price"] = update_doc["price"]
        update_doc["updated_at"] = _now()
        updated = collection.find_one_and_update(
            {"$or": _id_filters(doc_id)},
            {"$set": update_doc, "$setOnInsert": {"id": doc_id}},
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize_doc(updated))

    def partial_update(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        doc_id = _to_doc_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        serializer = self.serializer_class(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        update_doc = dict(serializer.validated_data)
        if "price" in update_doc and "base_price" not in update_doc:
            update_doc["base_price"] = update_doc["price"]
        update_doc["updated_at"] = _now()
        updated = collection.find_one_and_update(
            {"$or": _id_filters(doc_id)},
            {"$set": update_doc},
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize_doc(updated))

    def destroy(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        doc_id = _to_doc_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        result = collection.delete_one({"$or": _id_filters(doc_id)})
        if result.deleted_count == 0:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    list=extend_schema(tags=['Inventory']),
    create=extend_schema(tags=['Inventory']),
    retrieve=extend_schema(tags=['Inventory']),
    update=extend_schema(tags=['Inventory']),
    partial_update=extend_schema(tags=['Inventory']),
    destroy=extend_schema(tags=['Inventory']),
)
class ProductViewSet(BaseMongoViewSet):
    collection_name = "products"
    serializer_class = ProductSerializer
    search_fields = ["name", "sku", "description"]
    allowed_filters = ["category_id", "supplier_id", "is_active"]

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        doc_id = _to_doc_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        updated = collection.find_one_and_update(
            {"$or": _id_filters(doc_id)},
            {"$set": {"is_active": True, "updated_at": _now()}},
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize_doc(updated))

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        doc_id = _to_doc_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        updated = collection.find_one_and_update(
            {"$or": _id_filters(doc_id)},
            {"$set": {"is_active": False, "updated_at": _now()}},
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize_doc(updated))


@extend_schema_view(
    list=extend_schema(tags=['Inventory']),
    create=extend_schema(tags=['Inventory']),
    retrieve=extend_schema(tags=['Inventory']),
    update=extend_schema(tags=['Inventory']),
    partial_update=extend_schema(tags=['Inventory']),
    destroy=extend_schema(tags=['Inventory']),
)
class ProductCategoryViewSet(BaseMongoViewSet):
    collection_name = "product_categories"
    serializer_class = ProductCategorySerializer
    search_fields = ["name", "description"]


@extend_schema_view(
    list=extend_schema(tags=['Inventory']),
    create=extend_schema(tags=['Inventory']),
    retrieve=extend_schema(tags=['Inventory']),
    update=extend_schema(tags=['Inventory']),
    partial_update=extend_schema(tags=['Inventory']),
    destroy=extend_schema(tags=['Inventory']),
)
class SupplierViewSet(BaseMongoViewSet):
    collection_name = "suppliers"
    serializer_class = SupplierSerializer
    search_fields = ["name", "contact_person", "email"]
    allowed_filters = ["is_active"]

    @action(detail=True, methods=["get"])
    def products(self, request, pk=None):
        db = _db()
        if db is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [_serialize_doc(doc) for doc in db.products.find({"supplier_id": pk})]
        return Response(docs)


@extend_schema_view(
    list=extend_schema(tags=['Inventory']),
    create=extend_schema(tags=['Inventory']),
    retrieve=extend_schema(tags=['Inventory']),
    update=extend_schema(tags=['Inventory']),
    partial_update=extend_schema(tags=['Inventory']),
    destroy=extend_schema(tags=['Inventory']),
)
class InventoryItemViewSet(BaseMongoViewSet):
    collection_name = "inventory_items"
    serializer_class = InventoryItemSerializer
    search_fields = ["product_name", "product_sku", "warehouse_name", "location_in_warehouse"]
    allowed_filters = ["product_id", "warehouse_id", "is_tracked"]

    @action(detail=True, methods=["post"])
    def adjust_stock(self, request, pk=None):
        db = _db()
        if db is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        item_id = _to_doc_id(pk)
        if item_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        adjustment = _safe_int(request.data.get("adjustment", request.data.get("quantity", 0)))
        reason = request.data.get("reason", "Manual adjustment")
        item = db.inventory_items.find_one({"$or": _id_filters(item_id)})
        if not item:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        old_quantity = _safe_int(item.get("quantity", item.get("quantity_on_hand", 0)))
        new_quantity = old_quantity + adjustment
        set_payload = {"updated_at": _now(), "quantity": new_quantity, "quantity_on_hand": new_quantity}
        db.inventory_items.update_one(
            {"_id": item.get("_id")},
            {"$set": set_payload},
        )
        db.stock_movements.insert_one(
            {
                "inventory_item_id": str(item.get("id") or item.get("external_id") or item.get("_id")),
                "movement_type": "adjustment",
                "quantity": adjustment,
                "reason": reason,
                "previous_quantity": old_quantity,
                "new_quantity": new_quantity,
                "created_at": _now(),
            }
        )
        return Response(
            {
                "status": "stock adjusted",
                "old_quantity": old_quantity,
                "new_quantity": new_quantity,
                "adjustment": adjustment,
            }
        )

    @action(detail=False, methods=["get"])
    def low_stock(self, request):
        db = _db()
        if db is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = []
        for item in db.inventory_items.find():
            qty = _safe_int(item.get("quantity", item.get("quantity_on_hand", 0)))
            threshold = _safe_int(item.get("minimum_stock_level", item.get("reorder_point", 0)))
            if qty <= threshold:
                docs.append(_serialize_doc(item))
        return Response(docs)


@extend_schema_view(
    list=extend_schema(tags=['Inventory']),
    create=extend_schema(tags=['Inventory']),
    retrieve=extend_schema(tags=['Inventory']),
    update=extend_schema(tags=['Inventory']),
    partial_update=extend_schema(tags=['Inventory']),
    destroy=extend_schema(tags=['Inventory']),
)
class WarehouseViewSet(BaseMongoViewSet):
    collection_name = "warehouses"
    serializer_class = WarehouseSerializer
    search_fields = ["name", "location", "manager_name"]
    allowed_filters = ["is_active"]

    def list(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        if collection.count_documents({}) > 0:
            return super().list(request)

        db = _db()
        derived = {}
        for item in db.inventory_items.find({}, {"location": 1, "created_at": 1, "updated_at": 1}):
            bits = _warehouse_bits(item.get("location", ""))
            if not bits["warehouse_id"]:
                continue
            if bits["warehouse_id"] not in derived:
                derived[bits["warehouse_id"]] = {
                    "id": bits["warehouse_id"],
                    "name": bits["warehouse_name"],
                    "location": bits["warehouse_name"],
                    "manager_name": "",
                    "manager_email": "",
                    "phone": "",
                    "is_active": True,
                    "created_at": item.get("created_at"),
                    "updated_at": item.get("updated_at"),
                }
        return Response(list(derived.values()))

    @action(detail=True, methods=["get"])
    def inventory(self, request, pk=None):
        db = _db()
        if db is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        warehouse_name_guess = str(pk or "").replace("-", " ").title()
        docs = [
            _serialize_doc(doc)
            for doc in db.inventory_items.find(
                {"$or": [{"warehouse_id": pk}, {"location": {"$regex": f"^{warehouse_name_guess}", "$options": "i"}}]}
            )
        ]
        return Response(docs)

    @action(detail=True, methods=["get"])
    def stock_summary(self, request, pk=None):
        db = _db()
        if db is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        warehouse_id = _to_doc_id(pk)
        warehouse = db.warehouses.find_one({"$or": _id_filters(warehouse_id)}) if warehouse_id else None
        warehouse_name_guess = str(pk or "").replace("-", " ").title()
        items = list(
            db.inventory_items.find(
                {"$or": [{"warehouse_id": pk}, {"location": {"$regex": f"^{warehouse_name_guess}", "$options": "i"}}]}
            )
        )
        if not warehouse and not items:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        total_items = len(items)
        total_quantity = sum(_safe_int(item.get("quantity", item.get("quantity_on_hand", 0))) for item in items)
        low_stock_count = sum(
            1
            for item in items
            if _safe_int(item.get("quantity", item.get("quantity_on_hand", 0)))
            <= _safe_int(item.get("minimum_stock_level", item.get("reorder_point", 0)))
        )
        return Response(
            {
                "warehouse": (warehouse or {}).get("name", warehouse_name_guess),
                "total_items": total_items,
                "total_quantity": total_quantity,
                "low_stock_count": low_stock_count,
            }
        )


@extend_schema_view(
    list=extend_schema(tags=['Inventory']),
    retrieve=extend_schema(tags=['Inventory']),
)
class StockMovementViewSet(BaseMongoViewSet):
    collection_name = "stock_movements"
    serializer_class = StockMovementSerializer
    search_fields = ["reason"]
    allowed_filters = ["movement_type", "inventory_item_id"]

    http_method_names = ["get", "head", "options"]

    @action(detail=False, methods=["get"])
    def recent(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [_serialize_doc(doc) for doc in collection.find().sort("created_at", -1).limit(100)]
        return Response(docs)


@extend_schema_view(
    list=extend_schema(tags=['Inventory']),
    create=extend_schema(tags=['Inventory']),
    retrieve=extend_schema(tags=['Inventory']),
    update=extend_schema(tags=['Inventory']),
    partial_update=extend_schema(tags=['Inventory']),
    destroy=extend_schema(tags=['Inventory']),
)
class ProductVariantViewSet(BaseMongoViewSet):
    collection_name = "product_variants"
    serializer_class = ProductVariantSerializer
    search_fields = ["variant_name", "sku", "product_name"]
    allowed_filters = ["product_id", "is_active"]


@extend_schema_view(
    list=extend_schema(tags=['Inventory']),
    create=extend_schema(tags=['Inventory']),
    retrieve=extend_schema(tags=['Inventory']),
    update=extend_schema(tags=['Inventory']),
    partial_update=extend_schema(tags=['Inventory']),
    destroy=extend_schema(tags=['Inventory']),
)
class StockAlertViewSet(BaseMongoViewSet):
    collection_name = "stock_alerts"
    serializer_class = StockAlertSerializer
    search_fields = ["message"]
    allowed_filters = ["alert_type", "is_resolved", "inventory_item_id"]

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        doc_id = _to_doc_id(pk)
        if doc_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        updated = collection.find_one_and_update(
            {"$or": _id_filters(doc_id)},
            {"$set": {"is_resolved": True, "resolved_at": _now(), "updated_at": _now()}},
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize_doc(updated))

    @action(detail=False, methods=["get"])
    def unresolved(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [_serialize_doc(doc) for doc in collection.find({"is_resolved": False}).sort("created_at", -1)]
        return Response(docs)
