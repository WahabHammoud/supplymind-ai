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
    product_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    product_sku = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    product_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    quantity = serializers.IntegerField(required=False, min_value=1)
    unit_cost = serializers.FloatField(required=False, min_value=0)
    subtotal = serializers.FloatField(required=False, min_value=0)
    tax = serializers.FloatField(required=False, min_value=0, default=0)
    shipping = serializers.FloatField(required=False, min_value=0, default=0)
    discount = serializers.FloatField(required=False, min_value=0, default=0)
    currency = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    order_date = serializers.CharField()
    delivery_date = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    status = serializers.ChoiceField(
        choices=["pending", "approved", "delivered", "cancelled"], required=False, default="pending"
    )
    total_amount = serializers.FloatField(required=False, min_value=0)
    description = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    items = OrderItemSerializer(many=True, required=False)


class PurchaseOrderCreateSerializer(PurchaseOrderSerializer):
    def validate(self, attrs):
        order_date = attrs.get("order_date")
        delivery_date = attrs.get("delivery_date")
        if delivery_date and order_date and delivery_date < order_date:
            raise serializers.ValidationError("Delivery date cannot be before order date.")

        quantity = attrs.get("quantity")
        unit_cost = attrs.get("unit_cost")
        subtotal = attrs.get("subtotal")
        if subtotal is None and quantity is not None and unit_cost is not None:
            subtotal = round(quantity * unit_cost, 2)
            attrs["subtotal"] = subtotal

        tax = float(attrs.get("tax", 0) or 0)
        shipping = float(attrs.get("shipping", 0) or 0)
        discount = float(attrs.get("discount", 0) or 0)
        total_amount = attrs.get("total_amount")

        if total_amount is None and subtotal is not None:
            attrs["total_amount"] = round(float(subtotal) + tax + shipping - discount, 2)

        if attrs.get("total_amount") is None:
            raise serializers.ValidationError("total_amount is required (or provide quantity and unit_cost).")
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
