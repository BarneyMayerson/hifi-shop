from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from basket.models import Basket
from .models import Order, OrderItem
from .serializers import (
    OrderSerializer,
    CreateOrderSerializer,
    ConfirmOrderSerializer,
    PaymentSerializer,
    BasketToOrderAdapter,
)


class OrdersView(APIView):
    """
    Handle GET and POST for /api/orders
    GET - get user's orders
    POST - create new order from basket
    """

    def get(self, request: Request) -> Response:
        """GET /api/orders - Get user's orders."""
        orders = Order.objects.filter(user=request.user).prefetch_related("items__product")
        serializer = OrderSerializer(orders, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        """POST /api/orders - Create order from basket."""
        try:
            basket = Basket.objects.get(user=request.user)
        except Basket.DoesNotExist:
            return Response({"error": "Basket is empty"}, status=status.HTTP_400_BAD_REQUEST)

        if not basket.items.exists():
            return Response({"error": "Basket is empty"}, status=status.HTTP_400_BAD_REQUEST)

        request_data = BasketToOrderAdapter.extract_order_data(request.data, request.user)
        serializer = CreateOrderSerializer(data=request_data)

        if serializer.is_valid():
            order = Order.objects.create(
                user=request.user,
                full_name=serializer.validated_data["full_name"],
                email=serializer.validated_data["email"],
                phone=serializer.validated_data["phone"],
                delivery_type=serializer.validated_data["delivery_type"],
                payment_type=serializer.validated_data["payment_type"],
                city=serializer.validated_data.get("city", ""),
                address=serializer.validated_data.get("address", ""),
                status="created",
            )

            total_cost = 0
            for basket_item in basket.items.all():
                order_item = OrderItem.objects.create(
                    order=order,
                    product=basket_item.product,
                    product_title=basket_item.product.title,
                    quantity=basket_item.quantity,
                    price=basket_item.product.price,
                )
                total_cost += order_item.total_price

            order.total_cost = total_cost
            order.save()
            basket.items.all().delete()

            return Response({"orderId": order.id}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OrderDetailView(APIView):
    """
    Handle GET and POST for /api/orders/{id}
    GET - get order details
    POST - confirm order
    """

    def get(self, request: Request, id) -> Response:
        """GET /api/orders/{id} - Get order details."""
        order = get_object_or_404(
            Order.objects.prefetch_related("items__product__images", "items__product__tags"), id=id, user=request.user
        )
        serializer = OrderSerializer(order)

        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request: Request, id) -> Response:
        """POST /api/orders/{id} - Confirm order"""
        order = get_object_or_404(Order, id=id, user=request.user)
        serializer = ConfirmOrderSerializer(data=request.data)

        if serializer.is_valid():
            order.full_name = serializer.validated_data["full_name"]
            order.email = serializer.validated_data["email"]
            order.phone = serializer.validated_data["phone"]
            order.delivery_type = serializer.validated_data["delivery_type"]
            order.payment_type = serializer.validated_data["payment_type"]
            order.city = serializer.validated_data.get("city", "")
            order.address = serializer.validated_data.get("address", "")
            order.status = "accepted"
            order.save()

            return Response({"orderId": order.id}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PaymentView(APIView):
    """
    Handle POST /api/payment/{id}
    Process payment for order
    """

    def post(self, request: Request, id: int) -> Response:
        """POST /api/payment/{id} - Process payment for order."""
        order = get_object_or_404(Order, id=id, user=request.user)

        if order.status not in ["created", "accepted"]:
            return Response({"error": "Order cannot be paid in current status"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = PaymentSerializer(data=request.data)

        if serializer.is_valid():
            order.status = "processing"  # or whatever status indicates payment success
            order.save()

            # In real implementation, you would:
            # 1. Validate card details with payment provider
            # 2. Process the payment
            # 3. Handle success/failure responses

            return Response({"message": "Payment processed successfully"}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
