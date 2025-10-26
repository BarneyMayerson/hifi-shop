from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone


class Category(models.Model):
    """
    Model representing a product category.
    Supports hierarchical structure via parent-child relationship.
    """

    title = models.CharField(
        verbose_name="Title",
        max_length=120,
        help_text="Enter category title",
    )
    image = models.ImageField(
        verbose_name="Image",
        upload_to="categories/",
        blank=True,
        null=True,
        help_text="Optional image for the category.",
    )
    parent = models.ForeignKey(
        to="self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subcategories",
        verbose_name="Parent category",
        help_text="Parent category for hierarchical organization.",
    )

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["title"]
        indexes = [
            models.Index(fields=["parent", "title"]),
        ]

    def __str__(self) -> str:
        return self.title

    def get_image_alt(self) -> str:
        """Returns the alt text for the category image."""
        return f"Image of {self.title}"


class Tag(models.Model):
    """Model representing a product. Can be used for filtering."""

    name = models.CharField(verbose_name="Name", max_length=50)
    priority = models.PositiveIntegerField(verbose_name="Priority", default=0)

    class Meta:
        verbose_name = "Tag"
        verbose_name_plural = "Tags"
        ordering = ["-priority", "name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    """Model representing a product in the catalog."""

    title = models.CharField(verbose_name="Title", max_length=200)
    description = models.CharField(verbose_name="Description", blank=True)
    full_description = models.TextField(verbose_name="Full description", blank=True)
    price = models.DecimalField(verbose_name="Price", max_digits=10, decimal_places=2)
    count = models.PositiveIntegerField(verbose_name="Count")
    category = models.ForeignKey(
        to=Category,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="Category",
    )
    free_delivery = models.BooleanField(verbose_name="Free delivery", default=False)
    date = models.DateTimeField(verbose_name="Date added", auto_now_add=True)
    rating = models.FloatField(verbose_name="Rating", default=0.0)
    reviews_count = models.PositiveIntegerField(verbose_name="Reviews count", default=0)
    tags = models.ManyToManyField(to=Tag, blank=True, related_name="products")

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["-date"]

    def __str__(self):
        return self.title


class Specification(models.Model):
    """Model representing product specifications/characteristics"""

    product = models.ForeignKey(
        to=Product,
        on_delete=models.CASCADE,
        related_name="specifications",
        verbose_name="Product",
    )
    name = models.CharField(
        verbose_name="Specification name",
        max_length=100,
        help_text="e.g., Color, RAM, Storage, etc.",
    )
    value = models.CharField(
        verbose_name="Specification value",
        max_length=200,
        help_text="e.g., Black, 16GB, 512GB SSD, etc.",
    )

    class Meta:
        verbose_name = "Specification"
        verbose_name_plural = "Specifications"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name}: {self.value} for {self.product.title}"


class ProductImage(models.Model):
    """Model for multiple images of a product."""

    product = models.ForeignKey(
        to=Product,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name="Product",
    )
    image = models.ImageField(verbose_name="Image", upload_to="products/")
    alt = models.CharField(verbose_name="Description (alt)", max_length=200, blank=True)

    class Meta:
        verbose_name = "Product image"
        verbose_name_plural = "Product images"
        ordering = ["id"]

    def __str__(self):
        return f"Image for {self.product.title}"


class Sale(models.Model):
    """Model representing product sales/discounts"""

    product = models.ForeignKey(
        to=Product,
        on_delete=models.CASCADE,
        related_name="sales",
    )
    sale_price = models.DecimalField(
        verbose_name="Sale price",
        max_digits=10,
        decimal_places=2,
    )
    date_from = models.DateField(
        verbose_name="Sale start date",
        help_text="Format: MM-DD",
    )
    date_to = models.DateField(
        verbose_name="Sale end date",
        help_text="Format: MM-DD",
    )

    class Meta:
        verbose_name = "Sale"
        verbose_name_plural = "Sales"
        ordering = ["-date_from"]

    def __str__(self):
        return f"Sale: {self.product.title} - {self.sale_price}"

    def is_active(self):
        """Check if sale is currently active"""
        from django.utils import timezone

        today = timezone.now().date()

        return self.date_from <= today <= self.date_to

    @classmethod
    def get_active_sale_for_product(cls, product_id):
        """Get active sale for a product"""
        today = timezone.now().date()

        return cls.objects.filter(product_id=product_id, date_from__lte=today, date_to__gte=today).first()


class Review(models.Model):
    """Model representing product reviews"""

    product = models.ForeignKey("Product", on_delete=models.CASCADE, related_name="reviews")
    author = models.CharField(verbose_name="Author name", max_length=100)
    email = models.EmailField(verbose_name="Author email")
    text = models.TextField(verbose_name="Review text")
    rate = models.PositiveIntegerField(verbose_name="Rating", validators=[MinValueValidator(1), MaxValueValidator(5)])
    date = models.DateTimeField(verbose_name="Review date", auto_now_add=True)

    class Meta:
        verbose_name = "Review"
        verbose_name_plural = "Reviews"
        ordering = ["-date"]

    def __str__(self):
        return f"Review by {self.author} for {self.product.title}"

    def update_product_rating(self):
        """Update product's average rating and reviews count"""
        product = self.product
        reviews = product.reviews.all()

        if reviews:
            total_rating = sum(review.rate for review in reviews)
            average_rating = total_rating / len(reviews)
            product.rating = round(average_rating, 1)
            product.reviews_count = len(reviews)
            product.save(update_fields=["rating", "reviews_count"])
