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
    try:
        return ObjectId(str(value))
    except Exception:
        return None


def _serialize_doc(doc):
    if not doc:
        return doc
    out = dict(doc)
    out["id"] = str(out.pop("_id"))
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
        q = request.query_params.get("q")
        if q and self.search_fields:
            query["$or"] = [{field: {"$regex": q, "$options": "i"}} for field in self.search_fields]
        for field in self.allowed_filters:
            value = request.query_params.get(field)
            if value is not None and value != "":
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
        doc = serializer.validated_data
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
        doc = collection.find_one({"_id": doc_id})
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
        update_doc = serializer.validated_data
        update_doc["updated_at"] = _now()
        updated = collection.find_one_and_update(
            {"_id": doc_id},
            {"$set": update_doc},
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
        update_doc = serializer.validated_data
        update_doc["updated_at"] = _now()
        updated = collection.find_one_and_update(
            {"_id": doc_id},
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
        result = collection.delete_one({"_id": doc_id})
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
            {"_id": doc_id},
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
            {"_id": doc_id},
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
        adjustment = int(request.data.get("adjustment", 0))
        reason = request.data.get("reason", "Manual adjustment")
        item = db.inventory_items.find_one({"_id": item_id})
        if not item:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        old_quantity = int(item.get("quantity", 0))
        new_quantity = old_quantity + adjustment
        db.inventory_items.update_one(
            {"_id": item_id},
            {"$set": {"quantity": new_quantity, "updated_at": _now()}},
        )
        db.stock_movements.insert_one(
            {
                "inventory_item_id": str(item_id),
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
            qty = int(item.get("quantity", 0))
            threshold = int(item.get("minimum_stock_level", 0))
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

    @action(detail=True, methods=["get"])
    def inventory(self, request, pk=None):
        db = _db()
        if db is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [_serialize_doc(doc) for doc in db.inventory_items.find({"warehouse_id": pk})]
        return Response(docs)

    @action(detail=True, methods=["get"])
    def stock_summary(self, request, pk=None):
        db = _db()
        if db is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        warehouse = db.warehouses.find_one({"_id": _to_doc_id(pk)})
        if not warehouse:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        items = list(db.inventory_items.find({"warehouse_id": pk}))
        total_items = len(items)
        total_quantity = sum(int(item.get("quantity", 0)) for item in items)
        low_stock_count = sum(
            1 for item in items if int(item.get("quantity", 0)) <= int(item.get("minimum_stock_level", 0))
        )
        return Response(
            {
                "warehouse": warehouse.get("name"),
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
            {"_id": doc_id},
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
