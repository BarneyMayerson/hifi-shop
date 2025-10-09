from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import resolve

User = get_user_model()


@pytest.mark.auth
@pytest.mark.django_db
class TestSignIn:
    """Test suite for user sign-in endpoint"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def user_password(self) -> str:
        return "securepassword"

    @pytest.fixture
    def existing_user(self, user_password: str) -> User:
        user = User.objects.create_user(
            username="testuser",
            password=user_password,
            first_name="Test",
            last_name="User",
        )
        assert hasattr(user, "profile")

        return user

    def test_sign_in_route_exists(self) -> None:
        """URL /api/sign-in should resolve to a view."""
        resolved = resolve("/api/sign-in")

        assert resolved.func is not None

    def test_sign_in_disallows_get(self, client: Client) -> None:
        """GET request to /api/sign-in should return 405."""
        response = client.get("/api/sign-in")

        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    @pytest.mark.parametrize(
        "missing_field,expected_error",
        [
            ("username", "Username is required"),
            ("password", "Password is required"),
        ],
    )
    def test_sign_in_missing_required_fields(
        self,
        client: Client,
        existing_user: User,
        user_password: str,
        missing_field: str,
        expected_error: str,
    ) -> None:
        """POST without username or password returns 400."""
        data = {
            "username": "testuser",
            "password": user_password,
        }
        data.pop(missing_field)

        response = client.post(
            path="/api/sign-in",
            data=data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {"error": expected_error}

    def test_sign_in_with_invalid_credentials(
        self, client: Client, existing_user: User, user_password: str
    ) -> None:
        """POST with wrong password returns 500."""
        response = client.post(
            path="/api/sign-in",
            data={
                "username": "testuser",
                "password": "wrongpass",
            },
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.INTERNAL_SERVER_ERROR
        assert response.json() == {"error": "Invalid credentials"}

    @pytest.mark.django_db
    def test_sign_in_success_logs_in_user(
        self, client: Client, existing_user: User, user_password: str
    ) -> None:
        """Valid credentials login the user and return success."""
        response = client.post(
            path="/api/sign-in",
            data={
                "username": "testuser",
                "password": user_password,
            },
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK
        assert response.json() == {"message": "success", "user_id": existing_user.id}

        # Check that user is logged in
        assert client.session["_auth_user_id"] == str(existing_user.pk)
