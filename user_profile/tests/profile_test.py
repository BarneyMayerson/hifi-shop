from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import resolve
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
@pytest.mark.user_profile
class TestProfile:
    """Test suite for /api/profile endpoint"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def logged_in_user(self, client: Client) -> User:
        user = User.objects.create_user(
            username="testuser",
            password="thepassword",
            first_name="John",
            last_name="Doe",
            email="john@example.com",
        )
        user.profile.phone = "+375335152104"
        user.profile.save()
        client.login(username="testuser", password="thepassword")

        return user

    def test_api_profile_route_exists(self) -> None:
        """When URL /api/sign-up is requested it should resolve to a view."""
        resolved = resolve("/api/profile")

        assert resolved.func is not None

    def test_get_profile_returns_200_for_authenticated_user(self, client: Client, logged_in_user: User) -> None:
        """Authenticated user can GET /api/profile with user data"""
        response = client.get("/api/profile")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        assert data["fullName"] == "John Doe"
        assert data["email"] == "john@example.com"
        assert data["phone"] == "+375335152104"
        assert data["avatar"] is None

    def test_profile_get_response_format(self, client: APIClient, logged_in_user: User) -> None:
        """Test that GET /profile returns correct format according to swagger."""
        response = client.get("/api/profile")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert "fullName" in data
        assert "email" in data
        assert "phone" in data
        assert "avatar" in data

        assert isinstance(data["fullName"], str)
        assert isinstance(data["email"], str)
        assert isinstance(data["phone"], str)
        assert data["avatar"] is None or isinstance(data["avatar"], dict)

        assert data["fullName"] == "John Doe"
        assert data["email"] == "john@example.com"
        assert data["phone"] == "+375335152104"

        if data["avatar"]:
            assert "src" in data["avatar"]
            assert "alt" in data["avatar"]
            assert isinstance(data["avatar"]["src"], str)
            assert isinstance(data["avatar"]["alt"], str)

    def test_profile_get_with_avatar_format(self, client: APIClient, logged_in_user: User) -> None:
        """Test response format when user has avatar."""
        response = client.get("/api/profile")
        data = response.json()

        # Avatar should be present in response even if null
        assert "avatar" in data
        # For users without avatar, it should be None
        assert data["avatar"] is None

    def test_get_profile_returns_403_for_anonymous_user(self, client: Client) -> None:
        """Anonymous user can not GET /api/profile. It returns 403 Forbidden."""
        response = client.get("/api/profile")

        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_post_profile_updates_user_and_profile_data(self, client: Client, logged_in_user: User) -> None:
        """Authenticated user can POST /api/profile with valid data."""
        update_data = {
            "fullName": "Jane Smith",
            "email": "jane@example.com",
            "phone": "+375335152104",
        }

        response = client.post(
            path="/api/profile",
            data=update_data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        assert data["fullName"] == "Jane Smith"
        assert data["email"] == "jane@example.com"
        assert data["phone"] == "+375335152104"

        logged_in_user.refresh_from_db()
        logged_in_user.profile.refresh_from_db()

        assert logged_in_user.first_name == "Jane"
        assert logged_in_user.last_name == "Smith"
        assert logged_in_user.email == "jane@example.com"
        assert logged_in_user.profile.phone == "+375335152104"

    def test_post_profile_returns_400_on_invalid_data(self, client: Client, logged_in_user: User) -> None:
        """Invalid or missing fields return 400."""
        update_data = {
            "fullName": "A",
            "email": "not-email",
            "phone": "invalid-phone",
        }

        response = client.post(
            path="/api/profile",
            data=update_data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "error" in response.json()

    def test_post_profile_for_anonymous_user_returns_403(self, client: Client) -> None:
        """Anonymous user can not POST /api/profile. It returns 403 Forbidden."""
        response = client.post(
            path="/api/profile",
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.FORBIDDEN
