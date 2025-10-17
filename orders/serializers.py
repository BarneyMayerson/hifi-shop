from rest_framework import serializers

from catalog.serializers import ProductShortSerializer
from .models import OrderItem, Order


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for order items."""

    title = serializers.CharField(source="product_title", read_only=True)

    class Meta:
        model = OrderItem
        fields = ["title", "quantity", "price"]


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for Order model matching Swagger schema."""

    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    fullName = serializers.CharField(source="full_name")
    deliveryType = serializers.CharField(source="delivery_type")
    paymentType = serializers.CharField(source="payment_type")
    totalCost = serializers.DecimalField(source="total_cost", max_digits=10, decimal_places=2, read_only=True)
    products = OrderItemSerializer(many=True, read_only=True, source="items")

    class Meta:
        model = Order
        fields = [
            "id",
            "createdAt",
            "fullName",
            "email",
            "phone",
            "deliveryType",
            "paymentType",
            "totalCost",
            "status",
            "city",
            "address",
            "products",
        ]
        read_only_fields = ["id", "createdAt", "totalCost", "status"]


class CreateOrderSerializer(serializers.ModelSerializer):
    """Serializer for creating orders."""

    fullName = serializers.CharField(source="full_name", max_length=255)
    deliveryType = serializers.CharField(source="delivery_type")
    paymentType = serializers.CharField(source="payment_type")

    class Meta:
        model = Order
        fields = ["fullName", "email", "phone", "deliveryType", "paymentType", "city", "address"]

    def validate_deliveryType(self, value):
        """Validate delivery type."""
        valid_types = ["free", "express", "pickup"]

        if value not in valid_types:
            raise serializers.ValidationError(f"Delivery type must be one of: {', '.join(valid_types)}")

        return value

    def validate_paymentType(self, value):
        """Validate payment type."""
        valid_types = ["online", "card", "cash"]

        if value not in valid_types:
            raise serializers.ValidationError(f"Payment type must be one of: {', '.join(valid_types)}")

        return value


class ConfirmOrderSerializer(serializers.ModelSerializer):
    """Serializer for confirming orders."""

    fullName = serializers.CharField(source="full_name", max_length=255)
    deliveryType = serializers.CharField(source="delivery_type")
    paymentType = serializers.CharField(source="payment_type")

    class Meta:
        model = Order
        fields = ["fullName", "email", "phone", "deliveryType", "paymentType", "city", "address"]
