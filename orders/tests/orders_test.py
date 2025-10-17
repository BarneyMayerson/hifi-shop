from http import HTTPStatus

import pytest
from django.test import Client
from django.contrib.auth.models import User

from basket.models import Basket, BasketItem
from orders.models import Order, OrderItem


@pytest.mark.django_db
@pytest.mark.orders
class TestOrders:
    """Test suite for orders endpoints."""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def user(self) -> User:
        """Create test user."""
        return User.objects.create_user(username="testuser", password="pass1234", email="test@example.com")

    @pytest.fixture
    def authenticated_client(self, client: Client, user) -> Client:
        """Create authenticated client."""
        client.force_login(user)

        return client

    @pytest.fixture
    def create_products(self) -> list:
        """Create test products."""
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
    def create_order(self, user, create_products) -> Order:
        """Create test order."""
        order = Order.objects.create(
            user=user,
            full_name="Jane Doe",
            email="jane@example.com",
            phone="+1234567890",
            delivery_type="free",
            payment_type="online",
            status="accepted",
            city="New York",
            address="123 Main St",
            total_cost=1025.00,
        )

        products = create_products
        OrderItem.objects.create(order=order, product=products[0], quantity=1, price=1000.00)
        OrderItem.objects.create(order=order, product=products[1], quantity=1, price=25.00)

        return order

    def test_get_orders_returns_200(self, authenticated_client, create_order):
        """Authenticated user with orders can get list of the orders."""
        response = authenticated_client.get("/api/orders")

        assert response.status_code == HTTPStatus.OK

    def test_get_orders_structure(self, authenticated_client, create_order) -> None:
        """Orders response matches Order schema."""
        response = authenticated_client.get("/api/orders")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        assert isinstance(data, list)

        if data:
            order = data[0]
            expected_fields = {
                "id",
                "createdAt",
                "fullName",
                "email",
                "phone",
                "deliveryType",
                "paymentType",
                "totalCost",
                "status",
                "city",
                "address",
                "products",
            }

            assert set(order.keys()) == expected_fields

    def test_get_order_detail_returns_200(self, authenticated_client, create_order) -> None:
        """Existing order returns 200 with order details."""
        order = create_order
        response = authenticated_client.get(f"/api/orders/{order.id}")

        assert response.status_code == HTTPStatus.OK

    def test_get_order_detail_structure(self, authenticated_client, create_order) -> None:
        """Order detail matches Order schema."""
        order = create_order
        response = authenticated_client.get(f"/api/orders/{order.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        expected_fields = {
            "id",
            "createdAt",
            "fullName",
            "email",
            "phone",
            "deliveryType",
            "paymentType",
            "totalCost",
            "status",
            "city",
            "address",
            "products",
        }

        assert set(data.keys()) == expected_fields

    def test_create_order_returns_200(self, authenticated_client, user, create_products) -> None:
        """Basket with items when POST /api/orders returns 200 with order ID."""
        basket = Basket.objects.create(user=user)
        products = create_products
        BasketItem.objects.create(basket=basket, product=products[0], quantity=1)
        BasketItem.objects.create(basket=basket, product=products[1], quantity=2)
        order_data = {
            "fullName": "Jane Doe",
            "email": "jane@example.com",
            "phone": "+1234567890",
            "deliveryType": "free",
            "paymentType": "online",
            "city": "New York",
            "address": "123 Main St",
        }
        response = authenticated_client.post("/api/orders", data=order_data, content_type="application/json")

        assert response.status_code == HTTPStatus.OK

    def test_create_order_returns_order_id(self, authenticated_client, user, create_products) -> None:
        """Order creation returns order ID."""
        basket = Basket.objects.create(user=user)
        products = create_products
        BasketItem.objects.create(basket=basket, product=products[0], quantity=1)
        order_data = {
            "fullName": "John Doe",
            "email": "john@example.com",
            "phone": "+1234567890",
            "deliveryType": "free",
            "paymentType": "online",
            "city": "New York",
            "address": "123 Main St",
        }
        response = authenticated_client.post("/api/orders", data=order_data, content_type="application/json")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert "orderId" in data
        assert isinstance(data["orderId"], int)

    def test_confirm_order_returns_200(self, authenticated_client, create_order) -> None:
        """Existing order when POST /api/orders/{id} with order data returns 200."""
        order = create_order
        confirm_data = {
            "fullName": "John Doe",
            "email": "john@example.com",
            "phone": "+1234567890",
            "deliveryType": "free",
            "paymentType": "online",
            "city": "New York",
            "address": "123 Main St",
        }
        response = authenticated_client.post(
            f"/api/orders/{order.id}",
            data=confirm_data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

    def test_orders_require_authentication(self, client: Client) -> None:
        """Orders endpoints require authentication."""
        response = client.get("/api/orders")

        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_get_nonexistent_order_returns_404(self, authenticated_client) -> None:
        """Nonexistent order returns 404."""
        response = authenticated_client.get("/api/orders/999")

        assert response.status_code == HTTPStatus.NOT_FOUND

    def test_order_item_contains_product_title(self, authenticated_client, create_order):
        """Order items contain denormalized product title."""
        order = create_order
        response = authenticated_client.get(f"/api/orders/{order.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        products = data["products"]

        assert len(products) == 2
        assert products[0]["title"] == "Laptop"
        assert products[1]["title"] == "Mouse"
