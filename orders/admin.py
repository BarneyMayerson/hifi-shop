from django.contrib import admin
from django.utils.html import mark_safe
from django.urls import reverse
from django.utils import timezone

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """Inline for order items in Order admin."""

    model = OrderItem
    extra = 0
    readonly_fields = ("product_title", "price", "total_price", "product_link")
    fields = ("product_link", "product_title", "quantity", "price", "total_price")
    can_delete = False

    def product_link(self, obj):
        if obj.product:
            url = reverse("admin:catalog_product_change", args=[obj.product.id])

            return mark_safe(f'<a href="{url}">{obj.product.title}</a>')

        return "-"

    product_link.short_description = "Product"

    def total_price(self, obj):
        return f"${obj.total_price}"

    total_price.short_description = "Total"

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin for Order model with comprehensive management."""

    list_display = (
        "id",
        "user",
        "full_name",
        "total_cost_display",
        "status_badge",
        "payment_type",
        "delivery_type",
        "created_at",
        "is_recent",
    )
    list_filter = ("status", "delivery_type", "payment_type", "created_at")
    search_fields = ("id", "full_name", "email", "phone", "user__username", "user__email")
    readonly_fields = ("created_at", "total_cost", "user_link", "items_summary")
    inlines = [OrderItemInline]
    fieldsets = (
        (
            "Basic Information",
            {"fields": ("user_link", "status", "created_at")},
        ),
        (
            "Customer Details",
            {"fields": ("full_name", "email", "phone")},
        ),
        (
            "Delivery & Payment",
            {"fields": ("delivery_type", "payment_type", "city", "address")},
        ),
        (
            "Financial",
            {"fields": ("total_cost", "items_summary")},
        ),
    )
    list_select_related = ("user",)
    list_per_page = 20
    ordering = ("-created_at",)
    actions = ["mark_as_processing", "mark_as_shipped", "mark_as_delivered", "mark_as_cancelled"]

    @admin.display(description="Total Cost")
    def total_cost_display(self, obj):
        return f"${obj.total_cost}"

    @admin.display(description="Status")
    def status_badge(self, obj):
        status_colors = {
            "created": "gray",
            "accepted": "blue",
            "processing": "orange",
            "shipped": "purple",
            "delivered": "green",
            "cancelled": "red",
        }
        color = status_colors.get(obj.status, "gray")

        return mark_safe(
            f'<span style="background: {color}; color: white; padding: 4px 8px; border-radius: 12px; font-size: 12px;">{obj.get_status_display()}</span>',
        )

    @admin.display(boolean=True, description="Recent")
    def is_recent(self, obj):
        return (timezone.now() - obj.created_at).days <= 1

    @admin.display(description="User")
    def user_link(self, obj):
        if obj.user:
            url = reverse("admin:auth_user_change", args=[obj.user.id])

            return mark_safe(f'<a href="{url}">{obj.user.username}</a>')

        return "-"

    @admin.display(description="Items")
    def items_summary(self, obj):
        items = obj.items.all()
        if not items:
            return "No items"

        summary = []
        for item in items:
            summary.append(f"{item.quantity} × {item.product_title} (${item.price} each)")

        return mark_safe("<br>".join(summary))

    def mark_as_processing(self, request, queryset):
        updated = queryset.update(status="processing")
        self.message_user(request, f"{updated} orders marked as processing.")

    mark_as_processing.short_description = "Mark selected orders as processing"

    def mark_as_shipped(self, request, queryset):
        updated = queryset.update(status="shipped")
        self.message_user(request, f"{updated} orders marked as shipped.")

    mark_as_shipped.short_description = "Mark selected orders as shipped"

    def mark_as_delivered(self, request, queryset):
        updated = queryset.update(status="delivered")
        self.message_user(request, f"{updated} orders marked as delivered.")

    mark_as_delivered.short_description = "Mark selected orders as delivered"

    def mark_as_cancelled(self, request, queryset):
        updated = queryset.update(status="cancelled")
        self.message_user(request, f"{updated} orders marked as cancelled.")

    mark_as_cancelled.short_description = "Mark selected orders as cancelled"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Separate admin for OrderItems for detailed management."""

    list_display = (
        "id",
        "order_link",
        "product_link",
        "product_title",
        "quantity",
        "price_display",
        "total_price_display",
    )
    list_filter = ("order__status",)
    search_fields = ("product_title", "order__id", "order__full_name")
    readonly_fields = ("product_title", "price", "total_price_display")
    list_select_related = ("order", "product")
    list_per_page = 50

    @admin.display(description="Order")
    def order_link(self, obj):
        url = reverse("admin:orders_order_change", args=[obj.order.id])

        return mark_safe(f'<a href="{url}">Order #{obj.order.id}</a>')

    @admin.display(description="Product")
    def product_link(self, obj):
        if obj.product:
            url = reverse("admin:catalog_product_change", args=[obj.product.id])

            return mark_safe(f'<a href="{url}">{obj.product.title}</a>')

        return obj.product_title

    @admin.display(description="Price")
    def price_display(self, obj):
        return f"${obj.price}"

    @admin.display(description="Total")
    def total_price_display(self, obj):
        return f"${obj.total_price}"
