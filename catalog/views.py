from django.conf import settings
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Product, Sale, Tag
from .paginations import CatalogPagination, SalesPagination
from .serializers import (
    CategorySerializer,
    ProductShortSerializer,
    SaleItemSerializer,
    ProductFullSerializer,
    ReviewSerializer,
    TagSerializer,
)


class CategoriesView(APIView):
    permission_classes = [AllowAny]

    def get(self, request: Request) -> Response:
        categories = Category.objects.filter(parent__isnull=True)
        serializer = CategorySerializer(
            categories,
            many=True,
            context={"request": request},
        )

        return Response(serializer.data, status=status.HTTP_200_OK)


class CatalogListView(ListAPIView):
    """Return paginated list of products with optional filtering and sorting."""

    queryset = Product.objects.all()
    serializer_class = ProductShortSerializer
    permission_classes = [AllowAny]
    pagination_class = CatalogPagination

    def get_queryset(self):
        queryset = super().get_queryset()

        available = self.request.query_params.get("filter[available]")
        if available == "true":
            queryset = queryset.filter(count__gt=0)
        elif available == "false":
            queryset = queryset.filter(count=0)

        name = self.request.query_params.get("filter[name]")
        if name:
            queryset = queryset.filter(title__icontains=name)

        min_price = self.request.query_params.get("filter[minPrice]")
        max_price = self.request.query_params.get("filter[maxPrice]")
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        free_delivery = self.request.query_params.get("filter[freeDelivery]")
        if free_delivery == "true":
            queryset = queryset.filter(free_delivery=True)

        category_id = self.request.query_params.get("category")
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        tags_param = self.request.query_params.get("tags")
        if tags_param:
            # handle tags=1,2,3 or tags=1&tags=2&tags=3
            if isinstance(tags_param, str):
                tag_ids = [tag_id.strip() for tag_id in tags_param.split(",")]
            else:
                tag_ids = self.request.query_params.getlist("tags")

            valid_tag_ids = []
            for tag_id in tag_ids:
                try:
                    valid_tag_ids.append(int(tag_id))
                except (ValueError, TypeError):
                    continue

            if valid_tag_ids:
                for tag_id in valid_tag_ids:
                    queryset = queryset.filter(tags__id=tag_id)

        sort = self.request.query_params.get("sort", "date")
        sort_type = self.request.query_params.get("sortType", "dec")

        sort_fields = {
            "price": "price",
            "rating": "rating",
            "reviews": "reviews_count",
            "date": "date",
        }

        if sort in sort_fields:
            field = sort_fields[sort]
            if sort_type == "dec":
                queryset = queryset.order_by(f"-{field}")
            else:
                queryset = queryset.order_by(field)

        return queryset


class PopularProductsView(ListAPIView):
    """Return list of popular products. Popularity is determined by rating and reviews count."""

    serializer_class = ProductShortSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Product.objects.all().order_by("-rating", "-reviews_count")[:8]


class LimitedProductsView(ListAPIView):
    """Return list of limited edition products (low stock items)."""

    serializer_class = ProductShortSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Product.objects.filter(
            count__gt=0,
            count__lte=settings.LIMITED_PRODUCTS_THRESHOLD,
        ).order_by(
            "count"
        )[:16]

        return queryset


class BannersView(ListAPIView):
    """
    Return products for homepage banners.
    Typically features products with good images, high rating, and in stock.
    """

    serializer_class = ProductShortSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        from django.db.models import Exists, OuterRef
        from .models import ProductImage

        has_images = ProductImage.objects.filter(product=OuterRef("pk"))

        queryset = (
            Product.objects.filter(
                count__gt=0,
            )
            .annotate(has_image=Exists(has_images))
            .filter(has_image=True)
            .order_by("-rating", "-reviews_count")
        )[: settings.BANNERS_LIMIT]

        return queryset


class SalesView(ListAPIView):
    """Return paginated list of products with active sales."""

    serializer_class = SaleItemSerializer
    pagination_class = SalesPagination
    permission_classes = [AllowAny]

    def get_queryset(self):
        today = timezone.now().date()

        queryset = (
            Sale.objects.filter(date_from__lte=today, date_to__gte=today)
            .select_related("product")
            .prefetch_related("product__images")
        )

        return queryset


class ProductDetailView(RetrieveAPIView):
    """Return full details for a specific product."""

    queryset = Product.objects.all()
    serializer_class = ProductFullSerializer
    permission_classes = [AllowAny]
    lookup_field = "id"

    def get_queryset(self):
        return Product.objects.select_related("category").prefetch_related(
            "images",
            "tags",
            "specifications",
            "reviews",
        )


class ProductReviewView(CreateAPIView):
    """Handle POST /api/product/{id}/review."""

    serializer_class = ReviewSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        product_id = self.kwargs.get("id")
        product = get_object_or_404(Product, id=product_id)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save(product=product)
        review.update_product_rating()
        reviews = product.reviews.all()
        response_serializer = ReviewSerializer(reviews, many=True)

        return Response(response_serializer.data, status=status.HTTP_200_OK)


class TagsView(ListAPIView):
    """GET /api/tags - Get list of tags. Optional filtering by category."""

    serializer_class = TagSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Tag.objects.all()
        category_id = self.request.query_params.get("category")

        if category_id:
            queryset = queryset.filter(products__category_id=category_id).distinct()

        return queryset.order_by("-priority", "name")
