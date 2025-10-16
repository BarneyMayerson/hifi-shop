from rest_framework import serializers

from catalog.models import Product
from .models import BasketItem, Basket
from catalog.serializers import ProductShortSerializer


class BasketItemSerializer(serializers.ModelSerializer):
    """Serializer for basket items."""

    product = ProductShortSerializer(read_only=True)

    class Meta:
        model = BasketItem
        fields = ["product", "quantity"]


class BasketSerializer(serializers.ModelSerializer):
    """Serializer for basket."""

    items = BasketItemSerializer(many=True, read_only=True, source="items.all")

    class Meta:
        model = Basket
        fields = ["items"]


class AddToBasketSerializer(serializers.Serializer):
    """Serializer for adding items to basket."""

    id = serializers.IntegerField()
    count = serializers.IntegerField(min_value=1)

    def validate_id(self, value):
        """Validate that product exists."""
        try:
            Product.objects.get(id=value)
        except Product.DoesNotExist:
            raise serializers.ValidationError("Product does not exist")

        return value

    def validate(self, data):
        """Validate that product has sufficient stock."""
        product = Product.objects.get(id=data["id"])

        if product.count < data["count"]:
            raise serializers.ValidationError(f"Not enough stock. Available: {product.count}")

        return data
