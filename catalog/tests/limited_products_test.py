from http import HTTPStatus

import pytest
from django.test import Client


@pytest.mark.django_db
@pytest.mark.product_limited
class TestLimitedProducts:
    """Test suite for GET /api/products/limited"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def create_limited_products(self) -> list:
        """Create products with different stock levels"""
        from catalog.models import Category, Product

        cat = Category.objects.create(title="Electronics")

        products = [
            Product.objects.create(
                title="Limited Edition Product",
                price=1000.00,
                count=3,  # !
                category=cat,
                rating=4.8,
                reviews_count=50,
                free_delivery=True,
            ),
            Product.objects.create(
                title="Low Stock Product",
                price=500.00,
                count=5,  # !
                category=cat,
                rating=4.3,
                reviews_count=30,
                free_delivery=False,
            ),
            Product.objects.create(
                title="Normal Stock Product",
                price=200.00,
                count=50,  # !
                category=cat,
                rating=4.1,
                reviews_count=20,
                free_delivery=True,
            ),
            Product.objects.create(
                title="Out of Stock Product",
                price=150.00,
                count=0,  # !
                category=cat,
                rating=3.9,
                reviews_count=15,
                free_delivery=False,
            ),
            Product.objects.create(
                title="Very Limited Product",
                price=800.00,
                count=1,  # !
                category=cat,
                rating=4.5,
                reviews_count=10,
                free_delivery=True,
            ),
        ]

        return products

    def test_get_limited_products_returns_200(
        self, client: Client, create_limited_products
    ):
        """GET /api/products/limited returns 200 with list of limited products."""
        response = client.get("/api/products/limited")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert isinstance(data, list)

    def test_limited_products_ordered_by_stock(
        self, client: Client, create_limited_products
    ):
        """Limited products are ordered by stock level (ascending)."""
        response = client.get("/api/products/limited")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert data[0]["title"] == "Very Limited Product"
        assert data[0]["count"] == 1
        assert data[1]["title"] == "Limited Edition Product"
        assert data[1]["count"] == 3
        assert data[2]["title"] == "Low Stock Product"
        assert data[2]["count"] == 5

    def test_limited_products_structure(self, client: Client, create_limited_products):
        """The response matches ProductShort schema structure."""
        response = client.get("/api/products/limited")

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

    def test_limited_products_empty_result(self, client: Client):
        """Test when no products match limited criteria."""
        from catalog.models import Category, Product

        cat = Category.objects.create(title="Electronics")
        Product.objects.create(
            title="Normal Product",
            price=100.00,
            count=100,
            category=cat,
            rating=4.0,
            reviews_count=10,
        )

        response = client.get("/api/products/limited")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert data == []

    def test_limited_products_exclude_out_of_stock(
        self, client: Client, create_limited_products
    ):
        """Out of stock products are not included."""
        response = client.get("/api/products/limited")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        counts = [product["count"] for product in data]

        assert all(count > 0 for count in counts)
        assert 0 not in counts
