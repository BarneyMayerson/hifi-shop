from http import HTTPStatus

import pytest
from django.test import Client


@pytest.mark.django_db
@pytest.mark.product_popular
class TestPopularProducts:
    """Test suite for GET /api/products/popular."""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def create_popular_products(self) -> list:
        """Create products with different popularity metrics"""
        from catalog.models import Category, Product

        cat = Category.objects.create(title="Electronics")

        products = [
            Product.objects.create(
                title="High Rated Product",
                price=1000.00,
                count=10,
                category=cat,
                rating=4.9,
                reviews_count=150,
                free_delivery=True,
            ),
            Product.objects.create(
                title="Medium Rated Product",
                price=500.00,
                count=15,
                category=cat,
                rating=4.2,
                reviews_count=80,
                free_delivery=False,
            ),
            Product.objects.create(
                title="Low Rated Product",
                price=100.00,
                count=20,
                category=cat,
                rating=3.5,
                reviews_count=10,
                free_delivery=True,
            ),
            Product.objects.create(
                title="New Product",
                price=200.00,
                count=5,
                category=cat,
                rating=0.0,
                reviews_count=0,
                free_delivery=False,
            ),
        ]

        return products

    def test_get_popular_products_returns_200(
        self, client: Client, create_popular_products
    ):
        """GET /api/products/popular returns 200 with list of popular products."""
        response = client.get("/api/products/popular")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 4

    def test_popular_products_ordered_by_popularity(
        self, client: Client, create_popular_products
    ):
        """Test that popular products are ordered by popularity criteria."""
        response = client.get("/api/products/popular")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert data[0]["title"] == "High Rated Product"
        assert data[0]["rating"] == 4.9
        assert data[0]["reviews"] == 150

        assert data[1]["title"] == "Medium Rated Product"
        assert data[2]["title"] == "Low Rated Product"
        assert data[3]["title"] == "New Product"

    def test_popular_products_structure(self, client: Client, create_popular_products):
        """Test that response matches ProductShort schema structure."""
        response = client.get("/api/products/popular")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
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

    def test_popular_products_empty_database(self, client: Client):
        """Test that empty database returns empty list."""
        response = client.get("/api/products/popular")

        assert response.status_code == HTTPStatus.OK
        assert response.json() == []
