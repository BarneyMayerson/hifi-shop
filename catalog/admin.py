from django.contrib import admin
from django.utils.safestring import mark_safe

from .models import Category, Tag, Product, ProductImage, Sale, Review, Specification


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "parent", "get_subcategories_count")
    search_fields = ("title",)
    ordering = ("title",)

    @admin.display(description="Subcategories")
    def get_subcategories_count(self, obj):
        count = obj.subcategories.count()
        return f"{count} subcategory(ies)"


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "priority")
    list_editable = ("priority",)
    search_fields = ("name",)
    ordering = ("-priority", "name")


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ("image", "alt")


class SaleInline(admin.StackedInline):
    model = Sale
    can_delete = True
    extra = 0
    fieldsets = (
        (None, {"fields": ("sale_price",)}),
        ("Validity", {"fields": ("date_from", "date_to"), "classes": ("collapse",)}),
    )


class ReviewInline(admin.TabularInline):
    """
    Inline for reviews in Product admin.
    Allows to view and edit reviews directly from the product page.
    """

    model = Review
    extra = 0
    fields = ("author", "rate", "text", "date")
    readonly_fields = ("date",)
    can_delete = True
    show_change_link = True


class SpecificationInline(admin.TabularInline):
    """
    Inline for product specifications in Product admin.
    Allows to manage specifications directly from the product page.
    """

    model = Specification
    extra = 3
    fields = ("name", "value")
    can_delete = True
    show_change_link = True


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "price",
        "count",
        "rating",
        "reviews_count",
        "free_delivery",
        "has_sale",
        "has_specifications",
        "get_image_preview",
    )
    list_filter = ("category", "free_delivery", "tags")
    search_fields = ("title", "description", "category__title")
    readonly_fields = ("get_image_preview",)
    filter_horizontal = ("tags",)
    inlines = [ProductImageInline, SaleInline, ReviewInline, SpecificationInline]
    fieldsets = (
        ("Basic Info", {"fields": ("title", "category", "description", "full_description")}),
        ("Pricing & Stock", {"fields": ("price", "count")}),
        ("Attributes", {"fields": ("free_delivery", "tags")}),
        ("Ratings", {"fields": ("rating", "reviews_count"), "classes": ("collapse",)}),
    )

    @admin.display(boolean=True)
    def has_sale(self, obj):
        return obj.sales.exists()

    has_sale.short_description = "On Sale"

    @admin.display(boolean=True, description="Specs")
    def has_specifications(self, obj):
        return obj.specifications.exists()

    has_specifications.short_description = "Has Specs"

    @admin.display(description="Preview")
    def get_image_preview(self, obj):
        first_image = obj.images.first()
        if first_image and first_image.image:
            return mark_safe(f'<img src="{first_image.image.url}" style="max-height: 100px;">')
        return "No image"


@admin.register(Specification)
class SpecificationAdmin(admin.ModelAdmin):
    """
    Separate admin for Specifications to allow bulk management if needed.
    """

    list_display = ("product", "name", "value")
    list_filter = ("product__category",)
    search_fields = ("product__title", "name", "value")
    list_select_related = ("product",)
    ordering = ("product__title", "name")

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("product")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Separate admin for Reviews for centralized management."""

    list_display = ("product", "author", "rate", "date", "short_text", "is_recent")
    list_filter = ("rate", "date", "product__category")
    search_fields = ("author", "text", "product__title")
    list_select_related = ("product",)
    readonly_fields = ("date",)
    list_per_page = 50
    ordering = ("-date",)

    @admin.display(description="Text Preview")
    def short_text(self, obj):
        """Show first 50 characters of review text"""
        if len(obj.text) > 50:
            return f"{obj.text[:50]}..."
        return obj.text

    @admin.display(boolean=True, description="Recent")
    def is_recent(self, obj):
        """Check if review was created in last 7 days"""
        from django.utils import timezone

        return (timezone.now() - obj.date).days <= 7
