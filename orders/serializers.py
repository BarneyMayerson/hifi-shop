from django.contrib.auth.models import User
from rest_framework import serializers

from .models import OrderItem, Order


class BasketToOrderAdapter:
    """Adapter to handle basket data for order creation."""

    @staticmethod
    def extract_order_data(request_data, user: User):
        """
        Extract order data from basket array using user profile data.

        Args:
            request_data: Data from request (could be list or dict)
            user: Authenticated user object

        Returns:
            dict: Order data for serializer
        """
        if isinstance(request_data, list):
            return {
                "fullName": user.get_full_name() or "",
                "email": user.email or "",
                "phone": BasketToOrderAdapter._get_user_phone(user),
                "deliveryType": "free",
                "paymentType": "online",
                "city": BasketToOrderAdapter._get_user_city(user),
                "address": BasketToOrderAdapter._get_user_address(user),
            }
        return request_data

    @staticmethod
    def _get_user_phone(user):
        """Extract phone number from user profile."""
        if hasattr(user, "profile") and hasattr(user.profile, "phone"):
            return user.profile.phone or "+375296000000"
        return "+375296000000"

    @staticmethod
    def _get_user_city(user):
        """Extract city from user profile."""
        if hasattr(user, "profile") and hasattr(user.profile, "city"):
            return user.profile.city
        return ""

    @staticmethod
    def _get_user_address(user):
        """Extract address from user profile."""
        if hasattr(user, "profile") and hasattr(user.profile, "address"):
            return user.profile.address
        return ""


# class OrderItemSerializer(serializers.ModelSerializer):
#     """Serializer for order items."""
#
#     title = serializers.CharField(source="product_title", read_only=True)
#
#     class Meta:
#         model = OrderItem
#         fields = ["title", "quantity", "price"]


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for order items with full product data."""

    id = serializers.IntegerField(source="product.id")
    title = serializers.CharField(source="product_title", read_only=True)
    description = serializers.CharField(source="product.description", read_only=True)
    category = serializers.IntegerField(source="product.category_id", read_only=True)
    price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    count = serializers.IntegerField(source="quantity", read_only=True)
    date = serializers.DateTimeField(source="product.date", read_only=True)
    freeDelivery = serializers.BooleanField(source="product.free_delivery", read_only=True)
    images = serializers.SerializerMethodField()
    tags = serializers.SerializerMethodField()
    reviews = serializers.IntegerField(source="product.reviews_count", read_only=True)
    rating = serializers.FloatField(source="product.rating", read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "title",
            "description",
            "category",
            "price",
            "count",
            "date",
            "freeDelivery",
            "images",
            "tags",
            "reviews",
            "rating",
        ]

    def get_images(self, obj):
        from catalog.serializers import ProductImageSerializer

        return ProductImageSerializer(obj.product.images.all(), many=True).data

    def get_tags(self, obj):
        from catalog.serializers import TagSerializer

        return TagSerializer(obj.product.tags.all(), many=True).data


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
