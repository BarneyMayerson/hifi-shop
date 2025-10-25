from http import HTTPStatus

import pytest
from django.contrib.auth.models import User
from django.contrib.sessions.middleware import SessionMiddleware
from django.test import Client, RequestFactory

from basket.models import Basket, BasketItem
from basket.signals import merge_baskets_on_login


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

    def test_get_basket_empty(self, client: Client, create_basket):
        """Empty basket returns empty list."""
        response = client.get("/api/basket")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert data == []

    def test_add_item_to_basket_returns_200(self, client: Client, create_basket, create_products) -> None:
        """
        Product and basket when POST /api/basket with product data
        returns 200 with updated basket.
        """
        product = create_products[0]
        response = client.post(
            "/api/basket",
            data={"id": product.id, "count": 2},
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

    def test_add_item_to_basket_structure(self, client: Client, create_basket, create_products) -> None:
        """Basket response matches Basket schema."""
        product = create_products[0]
        response = client.post(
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

    def test_remove_item_from_basket(self, client: Client, create_basket, create_products) -> None:
        """DELETE /api/basket removes item."""
        product = create_products[0]
        client.post(
            "/api/basket",
            data={"id": product.id, "count": 2},
            content_type="application/json",
        )
        response = client.delete(
            "/api/basket",
            data={"id": product.id, "count": 1},
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

    def test_basket_dont_require_authentication(self, client: Client, create_products) -> None:
        """Basket endpoints require authentication."""
        response = client.get("/api/basket")

        assert response.status_code == HTTPStatus.OK

        # POST и DELETE
        product = create_products[0]
        response = client.post(
            "/api/basket",
            data={"id": product.id, "count": 1},
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

        response = client.delete(
            "/api/basket",
            data={"id": product.id, "count": 1},
            content_type="application/json",
        )
        assert response.status_code == HTTPStatus.OK

    def test_add_nonexistent_product_returns_error(self, client: Client, create_basket) -> None:
        """Adding nonexistent product returns error."""
        response = client.post(
            "/api/basket",
            data={"id": 999, "count": 1},
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST

    def test_anonymous_basket_creation(self, client: Client) -> None:
        """Anonymous user gets basket with session key."""
        factory = RequestFactory()
        request = factory.get("/api/basket")
        middleware = SessionMiddleware(lambda x: None)
        middleware.process_request(request)
        request.session.save()

        client.cookies["sessionid"] = request.session.session_key
        response = client.get("/api/basket")

        assert response.status_code == HTTPStatus.OK
        assert response.json() == []

    def test_basket_merge_on_login(self, client: Client, user: User, create_products) -> None:
        """Basket items are merged when user logs in."""
        factory = RequestFactory()
        request = factory.get("/")
        middleware = SessionMiddleware(lambda x: None)
        middleware.process_request(request)
        request.session.save()

        anonymous_basket = Basket.objects.create(session_key=request.session.session_key)
        product = create_products[0]
        BasketItem.objects.create(basket=anonymous_basket, product=product, quantity=2)

        merge_baskets_on_login(sender=None, request=request, user=user)
        user_basket = Basket.objects.get(user=user)

        assert user_basket.items.count() == 1
        assert user_basket.items.first().quantity == 2
        assert user_basket.items.first().product == product

        assert not Basket.objects.filter(session_key=request.session.session_key).exists()

    def test_basket_merge_handles_duplicate_products(self, client: Client, user: User, create_products) -> None:
        """Basket merge correctly handles duplicate products."""
        factory = RequestFactory()
        request = factory.get("/")
        middleware = SessionMiddleware(lambda x: None)
        middleware.process_request(request)
        request.session.save()

        user_basket = Basket.objects.create(user=user)
        product = create_products[0]
        BasketItem.objects.create(basket=user_basket, product=product, quantity=1)

        anonymous_basket = Basket.objects.create(session_key=request.session.session_key)
        BasketItem.objects.create(basket=anonymous_basket, product=product, quantity=3)

        merge_baskets_on_login(sender=None, request=request, user=user)

        user_basket.refresh_from_db()
        assert user_basket.items.count() == 1
        assert user_basket.items.first().quantity == 4  # 1 + 3
