from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import resolve

User = get_user_model()


@pytest.mark.auth
class TestSignOut:
    """Test suite for user sign-out endpoint"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def user_password(self) -> str:
        return "safepassword12"

    @pytest.fixture
    def logged_in_user(self, client: Client, user_password: str) -> User:
        user = User.objects.create_user(
            username="testuser",
            password=user_password,
            first_name="Jane",
            last_name="Doe",
        )
        client.login(username="testuser", password=user_password)

        return user

    def test_sign_out_route_exists(self) -> None:
        """URL /api/sign-out should resolve to a view."""
        resolved = resolve("/api/sign-out")

        assert resolved.func is not None

    def test_sign_out_disallows_get(self, client: Client) -> None:
        """GET request to /api/sign-out should return 405."""
        response = client.get("/api/sign-out")

        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    @pytest.mark.django_db
    def test_sign_out_logs_out_authenticated_user(
        self, client: Client, logged_in_user: User
    ) -> None:
        """POST /api/sign-out logs out the user and returns 200."""
        assert "_auth_user_id" in client.session

        response = client.post("/api/sign-out")

        assert response.status_code == HTTPStatus.OK
        assert response.json() == {"message": "success"}
        assert "_auth_user_id" not in client.session

    @pytest.mark.django_db
    def test_sign_out_on_unauthenticated_user_returns_200(self, client: Client) -> None:
        """POST /api/sign-out on anonymous user still returns 200."""
        response = client.post("/api/sign-out")

        assert response.status_code == HTTPStatus.OK
        assert response.json() == {"message": "success"}
