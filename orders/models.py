from django.conf import settings
from django.db import models

from catalog.models import Product


class Order(models.Model):
    """Model representing customer order."""

    STATUS_CHOICES = [
        ("created", "Created"),
        ("accepted", "Accepted"),
        ("processing", "Processing"),
        ("shipped", "Shipped"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]
    DELIVERY_TYPES = [
        ("free", "Free Delivery"),
        ("express", "Express Delivery"),
        ("pickup", "Pickup"),
    ]
    PAYMENT_TYPES = [
        ("online", "Online Payment"),
        ("card", "Card on Delivery"),
        ("cash", "Cash on Delivery"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    created_at = models.DateTimeField(auto_now_add=True)
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    delivery_type = models.CharField(max_length=10, choices=DELIVERY_TYPES, default="free")
    payment_type = models.CharField(max_length=10, choices=PAYMENT_TYPES, default="online")
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default="created")
    city = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)

    class Meta:
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.id} by {self.full_name}"

    def update_total_cost(self):
        """Update total cost based on order items."""
        self.total_cost = sum(item.total_price for item in self.items.all())
        self.save(update_fields=["total_cost"])


class OrderItem(models.Model):
    """Model representing item in order."""

    order = models.ForeignKey(to=Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    product_title = models.CharField(max_length=200, blank=True)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Order Item"
        verbose_name_plural = "Order Items"

    def __str__(self):
        return f"{self.quantity} x {self.product.title} (Order #{self.order.id})"

    @property
    def total_price(self):
        """Total price for this order item."""
        return self.price * self.quantity

    def save(self, *args, **kwargs):
        """Set price and title from product if not set."""
        if not self.product_title and self.product:
            self.product_title = self.product.title

        if not self.price:
            self.price = self.product.price

        super().save(*args, **kwargs)
