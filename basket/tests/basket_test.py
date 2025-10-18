from http import HTTPStatus

import pytest
from django.contrib.auth.models import User
from django.test import Client

from basket.models import Basket


@pytest.mark.django_db
@pytest.mark.basket
class TestBasket:
    """Test suite for basket endpoints"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def user(self) -> User:
        """Create test user"""
        return User.objects.create_user(username="testuser", password="pass1234", email="test@example.com")

    @pytest.fixture
    def authenticated_client(self, client: Client, user: User) -> Client:
        """Create authenticated client"""
        client.force_login(user)

        return client

    @pytest.fixture
    def create_products(self) -> list:
        """Create test products"""
        from catalog.models import Category, Product

        cat = Category.objects.create(title="Electronics")

        products = [
            Product.objects.create(
                title="Laptop",
                price=1000.00,
                count=10,
                category=cat,
            ),
            Product.objects.create(
                title="Mouse",
                price=25.00,
                count=50,
                category=cat,
            ),
        ]

        return products

    @pytest.fixture
    def create_basket(self, user) -> Basket:
        """Create basket for user"""
        return Basket.objects.create(user=user)

    def test_get_basket_returns_200(self, authenticated_client, create_basket) -> None:
        """GET /api/basket returns 200 with basket contents."""
        response = authenticated_client.get("/api/basket")

        assert response.status_code == HTTPStatus.OK

    def test_get_basket_empty(self, authenticated_client, create_basket):
        """Empty basket returns empty list."""
        response = authenticated_client.get("/api/basket")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert data == []

    def test_add_item_to_basket_returns_200(self, authenticated_client, create_basket, create_products) -> None:
        """
        Product and basket when POST /api/basket with product data
        returns 200 with updated basket.
        """
        product = create_products[0]
        response = authenticated_client.post(
            "/api/basket",
            data={"id": product.id, "count": 2},
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

    def test_add_item_to_basket_structure(self, authenticated_client, create_basket, create_products) -> None:
        """Basket response matches Basket schema."""
        product = create_products[0]
        response = authenticated_client.post(
            "/api/basket",
            data={"id": product.id, "count": 2},
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert isinstance(data, list)
        assert len(data) == 1

        item = data[0]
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
            "totalPrice",
        }

        assert set(item.keys()) == expected_fields
        assert item["id"] == product.id
        assert item["title"] == "Laptop"

    def test_remove_item_from_basket(self, authenticated_client, create_basket, create_products) -> None:
        """DELETE /api/basket removes item."""
        product = create_products[0]
        authenticated_client.post(
            "/api/basket",
            data={"id": product.id, "count": 2},
            content_type="application/json",
        )
        response = authenticated_client.delete(
            "/api/basket",
            data={"id": product.id, "count": 1},
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

    def test_basket_requires_authentication(self, client: Client) -> None:
        """Basket endpoints require authentication."""
        response = client.get("/api/basket")

        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_add_nonexistent_product_returns_error(self, authenticated_client, create_basket) -> None:
        """Adding nonexistent product returns error."""
        response = authenticated_client.post(
            "/api/basket",
            data={"id": 999, "count": 1},
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST
