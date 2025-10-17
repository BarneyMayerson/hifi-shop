from http import HTTPStatus

import pytest
from django.contrib.auth.models import User
from django.test import Client
from django.urls import resolve
from rest_framework.test import APIClient

from orders.models import Order


@pytest.mark.django_db
@pytest.mark.payment
class TestPayment:
    """Test suite for POST /api/payment/{id} endpoint"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def authenticated_client(self, client: Client, user) -> Client:
        """Create authenticated client."""
        client.force_login(user)

        return client

    @pytest.fixture
    def user(self) -> User:
        return User.objects.create_user(username="testuser", password="pass1234", email="test@example.com")

    @pytest.fixture
    def order(self, user: User) -> Order:
        return Order.objects.create(
            user=user,
            full_name="John Doe",
            email="john@example.com",
            phone="+375291234567",
            delivery_type="free",
            payment_type="online",
            status="created",
            total_cost=100.00,
        )

    def test_api_payment_route_exists(self) -> None:
        """URL /api/payment/{id} should resolve to a view."""
        resolved = resolve("/api/payment/1")

        assert resolved.func is not None

    def test_post_payment_returns_200_for_valid_data(self, authenticated_client: Client, order: Order) -> None:
        """Authenticated user can POST /api/payment/{id} with valid payment data."""
        payment_data = {"number": "4111111111111111", "name": "John Doe", "month": "12", "year": "2025", "code": "123"}
        response = authenticated_client.post(f"/api/payment/{order.id}", data=payment_data, format="json")

        assert response.status_code == HTTPStatus.OK
        assert response.json() == {"message": "Payment processed successfully"}

    def test_post_payment_returns_400_for_invalid_card_number(self, authenticated_client: Client, order: Order) -> None:
        """POST /api/payment/{id} returns 400 for invalid card number."""
        payment_data = {
            "number": "4111-1111-1111-1111",
            "name": "John Doe",
            "month": "12",
            "year": "2025",
            "code": "123",
        }
        response = authenticated_client.post(f"/api/payment/{order.id}", data=payment_data, format="json")

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "number" in response.json()

    def test_post_payment_returns_400_for_invalid_month(self, authenticated_client: Client, order: Order) -> None:
        """POST /api/payment/{id} returns 400 for invalid month."""
        payment_data = {
            "number": "4111111111111111",
            "name": "John Doe",
            "month": "13",
            "year": "2025",
            "code": "123",
        }
        response = authenticated_client.post(f"/api/payment/{order.id}", data=payment_data, format="json")

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "month" in response.json()

    def test_post_payment_returns_404_for_nonexistent_order(self, authenticated_client: Client) -> None:
        """POST /api/payment/{id} returns 404 for non-existent order."""
        payment_data = {"number": "4111111111111111", "name": "John Doe", "month": "12", "year": "2025", "code": "123"}
        response = authenticated_client.post("/api/payment/999", data=payment_data, format="json")

        assert response.status_code == HTTPStatus.NOT_FOUND

    def test_post_payment_returns_403_for_other_users_order(self, client: Client, order: Order) -> None:
        """User cannot pay for another user's order."""
        other_user = User.objects.create_user(username="otheruser", password="otherpass123")
        client.force_login(other_user)
        payment_data = {"number": "4111111111111111", "name": "John Doe", "month": "12", "year": "2025", "code": "123"}
        response = client.post(f"/api/payment/{order.id}", data=payment_data, format="json")

        assert response.status_code == HTTPStatus.NOT_FOUND

    def test_post_payment_returns_400_for_order_in_invalid_status(
        self, authenticated_client: Client, user: User
    ) -> None:
        """POST /api/payment/{id} returns 400 for order that cannot be paid."""
        delivered_order = Order.objects.create(
            user=user,
            full_name="John Doe",
            email="john@example.com",
            phone="+375291234567",
            delivery_type="free",
            payment_type="online",
            status="delivered",
            total_cost=100.00,
        )
        payment_data = {"number": "4111111111111111", "name": "John Doe", "month": "12", "year": "2025", "code": "123"}
        response = authenticated_client.post(f"/api/payment/{delivered_order.id}", data=payment_data, format="json")

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "error" in response.json()

    def test_post_payment_returns_401_for_unauthenticated_user(self, client: Client, order: Order) -> None:
        """Unauthenticated user cannot POST /api/payment/{id}."""
        payment_data = {"number": "4111111111111111", "name": "John Doe", "month": "12", "year": "2025", "code": "123"}
        response = client.post(f"/api/payment/{order.id}", data=payment_data, content_type="application/json")

        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_post_payment_returns_400_for_missing_required_fields(
        self, authenticated_client: Client, order: Order
    ) -> None:
        """POST /api/payment/{id} returns 400 for missing required fields."""
        payment_data = {
            "name": "John Doe",
            "month": "12",
            # missing number, year, code
        }
        response = authenticated_client.post(f"/api/payment/{order.id}", data=payment_data, format="json")

        assert response.status_code == HTTPStatus.BAD_REQUEST

        errors = response.json()
        assert "number" in errors
        assert "year" in errors
        assert "code" in errors
