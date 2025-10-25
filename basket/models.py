from django.conf import settings
from django.db import models

from catalog.models import Product


class Basket(models.Model):
    """Model representing user's shopping basket."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="basket",
        null=True,
        blank=True,
    )
    session_key = models.CharField(max_length=60, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Basket"
        verbose_name_plural = "Baskets"

    def __str__(self):
        if self.user:
            return f"Basket of {self.user.username}"

        return f"Anonymous basket ({self.session_key})"

    @property
    def total_items(self):
        """Total number of items in basket"""
        return sum(item.quantity for item in self.items.all())

    @property
    def total_price(self):
        """Total price of all items in basket with the sale if available."""
        return sum(item.total_price for item in self.items.all())


class BasketItem(models.Model):
    """Model representing item in shopping basket."""

    basket = models.ForeignKey(Basket, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Basket Item"
        verbose_name_plural = "Basket Items"
        unique_together = ["basket", "product"]

    def __str__(self):
        return f"{self.quantity} x {self.product.title}"

    @property
    def total_price(self):
        """Total price for this item (price * quantity) with the sale if available."""
        from catalog.models import Sale

        active_sale = Sale.get_active_sale_for_product(self.product.id)
        actual_price = active_sale.sale_price if active_sale else self.product.price

        return actual_price * self.quantity

    @property
    def actual_price(self):
        """Get actual price (with sale if available)"""
        from catalog.models import Sale

        active_sale = Sale.get_active_sale_for_product(self.product.id)
        return active_sale.sale_price if active_sale else self.product.price
