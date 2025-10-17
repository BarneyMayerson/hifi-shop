from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("orders", views.OrdersView.as_view(), name="orders"),
    path("orders/<int:id>", views.OrderDetailView.as_view(), name="order-detail"),
    path("payment/<int:id>", views.PaymentView.as_view(), name="payment"),
]
