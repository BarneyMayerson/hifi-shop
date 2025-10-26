from rest_framework import serializers

from .models import Category, ProductImage, Product, Tag, Sale, Review, Specification


class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for the Category model.
    Includes nested serialization of subcategories and formatted image field.
    """

    image = serializers.SerializerMethodField()
    subcategories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "title", "image", "subcategories"]

    def get_image(self, obj) -> dict:
        """Serializes the image field into a dictionary with 'src' and 'alt'."""
        request = self.context.get("request")

        image_data = {"src": None, "alt": obj.get_image_alt() if obj.image else "Image"}

        if obj.image and hasattr(obj.image, "url"):
            image_data["src"] = request.build_absolute_uri(obj.image.url) if request else obj.image.url

        return image_data

    def get_subcategories(self, obj) -> list:
        """Recursively serializes child categories. Returns empty list if no subcategories exist."""
        if obj.subcategories.exists():
            return CategorySerializer(
                obj.subcategories.all(),
                many=True,
                context=self.context,
            ).data

        return []


class ProductImageSerializer(serializers.ModelSerializer):
    src = serializers.SerializerMethodField()
    alt = serializers.CharField(read_only=True)

    class Meta:
        model = ProductImage
        fields = ["src", "alt"]

    def get_src(self, obj):
        request = self.context.get("request")
        if obj.image:
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url

        return None


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]


class ProductShortSerializer(serializers.ModelSerializer):
    """
    Serializer for Product model in short format.
    Matches the ProductShort schema from Swagger.
    """

    images = ProductImageSerializer(many=True, read_only=True, source="images.all")
    tags = TagSerializer(many=True, read_only=True)
    date = serializers.SerializerMethodField()
    freeDelivery = serializers.SerializerMethodField()
    reviews = serializers.IntegerField(source="reviews_count", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "category",
            "price",
            "count",
            "date",
            "title",
            "description",
            "freeDelivery",
            "images",
            "tags",
            "reviews",
            "rating",
        ]
        ref_name = "ProductShort"

    def get_date(self, obj):
        return obj.date.strftime("%a %b %d %Y %H:%M:%S GMT%z (%Z)")

    def get_freeDelivery(self, obj):
        return obj.free_delivery


class SaleItemSerializer(serializers.ModelSerializer):
    """Serializer for sale items matching."""

    id = serializers.CharField(source="product.id")
    price = serializers.DecimalField(
        source="product.price",
        max_digits=10,
        decimal_places=2,
    )
    title = serializers.CharField(source="product.title")
    images = serializers.SerializerMethodField()
    dateFrom = serializers.SerializerMethodField()
    dateTo = serializers.SerializerMethodField()
    salePrice = serializers.DecimalField(source="sale_price", max_digits=10, decimal_places=2)

    class Meta:
        model = Sale
        fields = ["id", "price", "salePrice", "dateFrom", "dateTo", "title", "images"]

    def get_images(self, obj):
        """Get product images"""
        images = obj.product.images.all()
        return ProductImageSerializer(images, many=True, context=self.context).data

    def get_dateFrom(self, obj):
        """Format date as MM-DD"""
        return obj.date_from.strftime("%m-%d")

    def get_dateTo(self, obj):
        """Format date as MM-DD"""
        return obj.date_to.strftime("%m-%d")


class ReviewSerializer(serializers.ModelSerializer):
    """Serializer for Review model matching Swagger schema."""

    class Meta:
        model = Review
        fields = ["author", "email", "text", "rate", "date"]
        read_only_fields = ["date"]

    def validate_rate(self, value):
        """Ensure rate is between 1 and 5"""
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5")

        return value

    def validate_email(self, value):
        """Basic email validation"""
        if not value or "@" not in value:
            raise serializers.ValidationError("Enter a valid email address")

        return value


class SpecificationSerializer(serializers.ModelSerializer):
    """Serializer for product specifications"""

    class Meta:
        model = Specification
        fields = ["name", "value"]


class ProductFullSerializer(serializers.ModelSerializer):
    """Serializer for full product details matching ProductFull schema."""

    images = ProductImageSerializer(many=True, read_only=True, source="images.all")
    tags = TagSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True, source="reviews.all")
    specifications = SpecificationSerializer(many=True, read_only=True, source="specifications.all")
    freeDelivery = serializers.BooleanField(source="free_delivery")
    fullDescription = serializers.CharField(source="full_description")
    price = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "category",
            "price",
            "count",
            "date",
            "title",
            "description",
            "fullDescription",
            "freeDelivery",
            "images",
            "tags",
            "reviews",
            "specifications",
            "rating",
        ]
        ref_name = "ProductFull"

    def get_date(self, obj):
        return obj.date.strftime("%a %b %d %Y %H:%M:%S GMT%z (%Z)")

    def get_price(self, obj):
        """Return sale price if active. Overwise return origin price."""
        from .models import Sale

        active_sale = Sale.get_active_sale_for_product(obj.id)
        if active_sale:
            return active_sale.sale_price
        return obj.price
