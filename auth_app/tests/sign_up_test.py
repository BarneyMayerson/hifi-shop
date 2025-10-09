from http import HTTPStatus
from typing import Dict, Any

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import resolve

User = get_user_model()


@pytest.mark.auth
class TestSignUp:
    """Test suite for user registration endpoint"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def valid_user_data(self) -> Dict[str, Any]:
        return {"name": "John Doe", "username": "johndoe", "password": "securepass123"}

    def test_sign_up_route_exists(self):
        """When URL /api/sign-up is requested it should resolve to a view."""
        resolved = resolve("/api/sign-up")

        assert resolved.func is not None

    def test_sign_up_disallows_get(self, client: Client) -> None:
        """GET request to /api/sign-up should return 405 Method Not Allowed."""
        response = client.get("/api/sign-up")

        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    @pytest.mark.parametrize(
        "missing_field,expected_error",
        [
            ("name", "Name is required"),
            ("username", "Username is required"),
            ("password", "Password is required"),
        ],
    )
    def test_sign_up_missing_required_fields(
        self,
        client: Client,
        valid_user_data: Dict[str, Any],
        missing_field: str,
        expected_error: str,
    ) -> None:
        """POST /api/sign-up with missing required fields returns 400."""
        data = valid_user_data.copy()
        data.pop(missing_field)

        response = client.post(
            path="/api/sign-up",
            data=data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {"error": expected_error}

    @pytest.mark.parametrize(
        "field,value,expected_error",
        [
            ("name", "Jo", "Name must be between 4 and 20 characters"),
            ("name", "A" * 21, "Name must be between 4 and 20 characters"),
            ("username", "joh", "Username must be between 4 and 20 characters"),
            ("username", "A" * 21, "Username must be between 4 and 20 characters"),
            ("password", "1234567", "Password must be between 8 and 32 characters"),
            ("password", "A" * 33, "Password must be between 8 and 32 characters"),
        ],
    )
    def test_sign_up_field_length_validation(
        self,
        client: Client,
        valid_user_data: Dict[str, Any],
        field: str,
        value: str,
        expected_error: str,
    ) -> None:
        """POST /api/sign-up with invalid field lengths returns 400."""
        data = valid_user_data.copy()
        data[field] = value

        response = client.post(
            path="/api/sign-up",
            data=data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {"error": expected_error}

    @pytest.mark.django_db
    def test_sign_up_creates_user_and_profile_with_valid_data(
        self, client: Client, valid_user_data: Dict[str, Any]
    ) -> None:
        """POST /api/sign-up with valid data creates user and profile."""
        response = client.post(
            path="/api/sign-up",
            data=valid_user_data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

        response_data = response.json()

        assert response_data == {
            "message": "success",
            "user_id": response_data["user_id"],
        }

        user = User.objects.get(username=valid_user_data["username"])
        assert user.first_name == "John"
        assert user.last_name == "Doe"

        assert hasattr(user, "profile")
        assert user.profile.name == valid_user_data["name"]

        # Verify user is logged in
        assert client.session["_auth_user_id"] == str(user.pk)

    @pytest.mark.django_db
    def test_sign_up_prevents_duplicate_username(
        self, client: Client, valid_user_data: Dict[str, Any]
    ) -> None:
        """POST /api/sign-up with existing username returns error."""
        User.objects.create_user(
            username=valid_user_data["username"], password=valid_user_data["password"]
        )

        # Try to create duplicate
        response = client.post(
            path="/api/sign-up",
            data=valid_user_data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.INTERNAL_SERVER_ERROR
