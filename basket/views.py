from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import Product
from .models import Basket, BasketItem
from .serializers import AddToBasketSerializer, BasketProductSerializer


class BasketView(APIView):
    """Handle basket operations: GET, POST, DELETE."""

    def get_basket(self, request: Request) -> Basket:
        """Get or create basket for authenticated user"""
        basket, created = Basket.objects.get_or_create(user=request.user)

        return basket

    def get_basket_response(self, basket, request):
        """Get serialized basket items for response."""
        basket_items = basket.items.select_related("product").prefetch_related("product__images", "product__tags").all()

        return BasketProductSerializer(basket_items, many=True, context={"request": request}).data

    def get(self, request: Request) -> Response:
        """Get basket contents."""
        basket = self.get_basket(request)
        basket_data = self.get_basket_response(basket, request)

        return Response(basket_data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        """Add item to basket."""
        basket = self.get_basket(request)
        serializer = AddToBasketSerializer(data=request.data)

        if serializer.is_valid():
            product_id = serializer.validated_data["id"]
            quantity = serializer.validated_data["count"]

            product = get_object_or_404(Product, id=product_id)

            basket_item, created = BasketItem.objects.get_or_create(
                basket=basket,
                product=product,
                defaults={"quantity": quantity},
            )

            if not created:
                basket_item.quantity += quantity
                basket_item.save()

            basket_data = self.get_basket_response(basket, request)

            return Response(basket_data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request: Request) -> Response:
        """Remove item from basket."""
        basket = self.get_basket(request)
        serializer = AddToBasketSerializer(data=request.data)

        if serializer.is_valid():
            product_id = serializer.validated_data["id"]
            quantity_to_remove = serializer.validated_data["count"]

            try:
                basket_item = BasketItem.objects.get(basket=basket, product_id=product_id)

                if basket_item.quantity <= quantity_to_remove:
                    basket_item.delete()
                else:
                    basket_item.quantity -= quantity_to_remove
                    basket_item.save()

                basket_data = self.get_basket_response(basket, request)
                return Response(basket_data, status=status.HTTP_200_OK)

            except BasketItem.DoesNotExist:
                return Response({"error": "Product not found in basket"}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
