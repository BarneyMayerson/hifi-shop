from rest_framework import serializers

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


class PaymentSerializer(serializers.Serializer):
    """Serializer for payment data matching Swagger Payment schema."""

    number = serializers.CharField(max_length=16, min_length=16)
    name = serializers.CharField(max_length=255)
    month = serializers.CharField(max_length=2, min_length=2)
    year = serializers.CharField(max_length=4, min_length=4)
    code = serializers.CharField(max_length=3, min_length=3)

    def validate_number(self, value):
        """Validate card number contains only digits."""
        if not value.isdigit():
            raise serializers.ValidationError("Card number must contain only digits")

        return value

    def validate_month(self, value):
        """Validate month is between 01 and 12."""
        if not value.isdigit() or not (1 <= int(value) <= 12):
            raise serializers.ValidationError("Month must be between 01 and 12")

        return value

    def validate_year(self, value):
        """Validate year is current or future."""
        if not value.isdigit():
            raise serializers.ValidationError("Year must contain only digits")

        return value

    def validate_code(self, value):
        """Validate CVV code contains only digits."""
        if not value.isdigit():
            raise serializers.ValidationError("CVV code must contain only digits")

        return value
