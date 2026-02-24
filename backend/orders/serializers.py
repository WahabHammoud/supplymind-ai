from rest_framework import serializers


class OrderItemSerializer(serializers.Serializer):
    product_id = serializers.CharField()
    product_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    quantity = serializers.IntegerField(min_value=1)
    unit_price = serializers.FloatField(min_value=0)
    total_price = serializers.FloatField(required=False, min_value=0)
    description = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def validate(self, attrs):
        if attrs.get("total_price") is None:
            attrs["total_price"] = round(attrs["quantity"] * attrs["unit_price"], 2)
        return attrs


class PurchaseOrderSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    order_number = serializers.CharField(read_only=True)
    supplier_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    supplier_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    order_date = serializers.CharField()
    delivery_date = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    status = serializers.ChoiceField(
        choices=["pending", "approved", "delivered", "cancelled"], required=False, default="pending"
    )
    total_amount = serializers.FloatField(min_value=0)
    description = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    items = OrderItemSerializer(many=True, required=False)


class PurchaseOrderCreateSerializer(PurchaseOrderSerializer):
    def validate(self, attrs):
        order_date = attrs.get("order_date")
        delivery_date = attrs.get("delivery_date")
        if delivery_date and order_date and delivery_date < order_date:
            raise serializers.ValidationError("Delivery date cannot be before order date.")
        return attrs


class SalesOrderSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    order_number = serializers.CharField(read_only=True)
    customer_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    customer_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    order_date = serializers.CharField()
    delivery_date = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    status = serializers.ChoiceField(
        choices=["pending", "confirmed", "shipped", "delivered", "cancelled"], required=False, default="pending"
    )
    total_amount = serializers.FloatField(min_value=0)
    description = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    items = OrderItemSerializer(many=True, required=False)


class SalesOrderCreateSerializer(SalesOrderSerializer):
    def validate(self, attrs):
        order_date = attrs.get("order_date")
        delivery_date = attrs.get("delivery_date")
        if delivery_date and order_date and delivery_date < order_date:
            raise serializers.ValidationError("Delivery date cannot be before order date.")
        return attrs
