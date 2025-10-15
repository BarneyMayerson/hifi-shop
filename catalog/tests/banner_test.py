from http import HTTPStatus

import pytest
from django.test import Client


@pytest.mark.django_db
@pytest.mark.banners
class TestBanners:
    """Test suite for GET /api/banners"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def create_banner_products(self) -> list:
        """Create products that can be used in banners."""
        from catalog.models import Category, Product, ProductImage

        cat = Category.objects.create(title="Electronics")

        products = [
            Product.objects.create(
                title="Featured Laptop",
                price=1200.00,
                count=15,
                category=cat,
                rating=4.8,
                reviews_count=89,
                free_delivery=True,
            ),
            Product.objects.create(
                title="Special Offer Monitor",
                price=300.00,
                count=8,
                category=cat,
                rating=4.6,
                reviews_count=45,
                free_delivery=False,
            ),
            Product.objects.create(
                title="New Arrival Headphones",
                price=150.00,
                count=25,
                category=cat,
                rating=4.4,
                reviews_count=32,
                free_delivery=True,
            ),
        ]

        # Adding images for banners
        for product in products:
            ProductImage.objects.create(
                product=product,
                image=f"banners/{product.title.lower().replace(' ', '_')}.jpg",
                alt=f"Banner image for {product.title}",
            )

        return products

    def test_get_banners_returns_200(self, client: Client, create_banner_products):
        """GET /api/banners returns 200 with list of banner products."""
        response = client.get("/api/banners")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert isinstance(data, list)

    def test_banners_products_structure(self, client: Client, create_banner_products):
        """The response matches ProductShort schema structure."""
        response = client.get("/api/banners")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        if data:
            product = data[0]
            expected_fields = {
                "id",
                "category",
                "price",
                "count",
                "date",
                "title",
                "description",
                "freeDelivery",
                "images",
                "tags",
                "reviews",
                "rating",
            }

            assert set(product.keys()) == expected_fields

    def test_banners_products_have_images(self, client: Client, create_banner_products):
        """Banner products have images (important for banners display)."""
        response = client.get("/api/banners")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        for product in data:
            assert "images" in product
            assert len(product["images"]) > 0
            assert product["images"][0]["src"] is not None

    def test_banners_limited_number(self, client: Client, create_banner_products):
        """Banners return limited number of products (e.g., for carousel)."""
        response = client.get("/api/banners")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert len(data) <= 5

    def test_banners_empty_database(self, client: Client):
        """Empty database returns empty list."""
        response = client.get("/api/banners")

        assert response.status_code == HTTPStatus.OK
        assert response.json() == []

    def test_banners_only_available_products(
        self, client: Client, create_banner_products
    ):
        """Out-of-stock products are not shown in banners."""
        from catalog.models import Category, Product

        cat = Category.objects.create(title="Electronics")
        Product.objects.create(
            title="Out of Stock Banner",
            price=100.00,
            count=0,  # !!
            category=cat,
            rating=4.0,
            reviews_count=10,
        )

        response = client.get("/api/banners")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        counts = [product["count"] for product in data]

        assert all(count > 0 for count in counts)
