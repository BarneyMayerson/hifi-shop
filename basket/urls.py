from django.urls import path
from . import views

app_name = "basket"

urlpatterns = [
    path("basket", views.BasketView.as_view(), name="basket"),
]
