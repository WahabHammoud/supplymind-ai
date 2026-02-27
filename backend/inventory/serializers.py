from rest_framework import serializers


class ProductCategorySerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    parent_category_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    is_active = serializers.BooleanField(required=False, default=True)
    tenant_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    created_at = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    updated_at = serializers.CharField(required=False, allow_blank=True, allow_null=True)


class SupplierSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    contact_person = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    email = serializers.EmailField(required=False, allow_blank=True, allow_null=True)
    phone = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    address = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    website = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    is_active = serializers.BooleanField(required=False, default=True)


class ProductVariantSerializer(serializers.Serializer):
    id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    product_id = serializers.CharField()
    product_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    variant_name = serializers.CharField(max_length=255)
    sku = serializers.CharField(max_length=100)
    price = serializers.FloatField(required=False, default=0)
    cost = serializers.FloatField(required=False, default=0)
    weight = serializers.FloatField(required=False, default=0)
    is_active = serializers.BooleanField(required=False, default=True)
    tenant_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    created_at = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    updated_at = serializers.CharField(required=False, allow_blank=True, allow_null=True)


class ProductSerializer(serializers.Serializer):
    id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    sku = serializers.CharField(max_length=100)
    category_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    supplier_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    price = serializers.FloatField(required=False, default=0)
    base_price = serializers.FloatField(required=False, default=0)
    cost = serializers.FloatField(required=False, default=0)
    weight = serializers.FloatField(required=False, default=0)
    dimensions = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    is_active = serializers.BooleanField(required=False, default=True)
    tenant_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    created_at = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    updated_at = serializers.CharField(required=False, allow_blank=True, allow_null=True)


class WarehouseSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    location = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    manager_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    manager_email = serializers.EmailField(required=False, allow_blank=True, allow_null=True)
    phone = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    is_active = serializers.BooleanField(required=False, default=True)


class InventoryItemSerializer(serializers.Serializer):
    product_id = serializers.CharField()
    product_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    product_sku = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    warehouse_id = serializers.CharField()
    warehouse_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    quantity = serializers.IntegerField(required=False, default=0)
    minimum_stock_level = serializers.IntegerField(required=False, default=0)
    maximum_stock_level = serializers.IntegerField(required=False, default=0)
    reorder_point = serializers.IntegerField(required=False, default=0)
    location_in_warehouse = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    is_tracked = serializers.BooleanField(required=False, default=True)


class StockMovementSerializer(serializers.Serializer):
    inventory_item_id = serializers.CharField()
    movement_type = serializers.CharField(max_length=100)
    quantity = serializers.IntegerField()
    reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    reference_number = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    previous_quantity = serializers.IntegerField(required=False, allow_null=True)
    new_quantity = serializers.IntegerField(required=False, allow_null=True)
    created_by = serializers.CharField(required=False, allow_blank=True, allow_null=True)


class StockAlertSerializer(serializers.Serializer):
    inventory_item_id = serializers.CharField()
    alert_type = serializers.CharField(max_length=100)
    message = serializers.CharField()
    threshold_value = serializers.IntegerField(required=False, allow_null=True)
    is_resolved = serializers.BooleanField(required=False, default=False)
    resolved_at = serializers.CharField(required=False, allow_blank=True, allow_null=True)
