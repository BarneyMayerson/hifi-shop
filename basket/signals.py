from django.contrib.auth import user_logged_in
from django.dispatch import receiver

from .models import Basket


@receiver(user_logged_in)
def merge_baskets_on_login(sender, request, user, **kwargs):
    """Merge anonymous user's basket with user's basket on login."""
    if not request.session.session_key:
        return

    anonymous_basket = Basket.objects.filter(session_key=request.session.session_key, user__isnull=True).first()

    if not anonymous_basket or not anonymous_basket.items.exists():
        return

    user_basket, created = Basket.objects.get_or_create(user=user)

    for anonymous_item in anonymous_basket.items.all():
        user_item = user_basket.items.filter(product=anonymous_item.product).first()

        if user_item:
            user_item.quantity += anonymous_item.quantity
            user_item.save()
        else:
            user_basket.items.create(product=anonymous_item.product, quantity=anonymous_item.quantity)

    anonymous_basket.delete()
