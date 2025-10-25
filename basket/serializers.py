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


class BasketProductSerializer(serializers.Serializer):
    """Serializer for products in basket (OrderProduct in swagger)."""

    id = serializers.IntegerField(source="product.id")
    category = serializers.IntegerField(source="product.category_id")
    price = serializers.SerializerMethodField()
    count = serializers.IntegerField(source="quantity")
    date = serializers.DateTimeField(source="product.date")
    title = serializers.CharField(source="product.title")
    description = serializers.CharField(source="product.description")
    freeDelivery = serializers.BooleanField(source="product.free_delivery")
    images = serializers.SerializerMethodField()
    tags = serializers.SerializerMethodField()
    reviews = serializers.IntegerField(source="product.reviews_count")
    rating = serializers.FloatField(source="product.rating")
    totalPrice = serializers.SerializerMethodField()

    def get_price(self, obj):
        """Return sale price is the sale as active."""
        from catalog.models import Sale

        active_sale = Sale.get_active_sale_for_product(obj.product.id)

        if active_sale:
            return active_sale.sale_price

        return obj.product.price

    def get_images(self, obj):
        from catalog.serializers import ProductImageSerializer

        return ProductImageSerializer(obj.product.images.all(), many=True).data

    def get_tags(self, obj):
        from catalog.serializers import TagSerializer

        return TagSerializer(obj.product.tags.all(), many=True).data

    def get_totalPrice(self, obj):
        """Total price for this basket item with the sale if available."""
        from catalog.models import Sale

        active_sale = Sale.get_active_sale_for_product(obj.product.id)
        actual_price = active_sale.sale_price if active_sale else obj.product.price

        return actual_price * obj.quantity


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
