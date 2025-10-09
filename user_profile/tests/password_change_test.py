from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model, authenticate
from django.test import Client


User = get_user_model()


@pytest.mark.django_db
@pytest.mark.user_profile
class TestPasswordChange:
    """Test suite for POST /api/profile/password"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def logged_in_user(self, client: Client):
        user = User.objects.create_user(
            username="testuser",
            password="thepassword",
            first_name="John",
            last_name="Doe",
            email="john@example.com",
        )
        client.login(username="testuser", password="thepassword")

        return user

    def test_change_password_success(self, client: Client, logged_in_user: User):
        """User can change a password and use to liogin with new one."""
        user_password = "thepassword"
        new_password = "newpassword"

        response = client.post(
            path="/api/profile/password",
            data={
                "currentPassword": user_password,
                "newPassword": new_password,
            },
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK
        assert response.json() == {"message": "success"}

        assert not authenticate(username="testuser", password=user_password)
        assert authenticate(username="testuser", password=new_password)

    def test_change_password_with_missing_fields(
        self, client: Client, logged_in_user: User
    ):
        """Check for missing current or new password."""
        response = client.post(
            path="/api/profile/password",
            data={"currentPassword": "old"},
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {
            "error": "Both currentPassword and newPassword are required"
        }

    def test_change_password_with_wrong_current_password(
        self, client: Client, logged_in_user: User
    ):
        """Check for correct current password."""
        response = client.post(
            path="/api/profile/password",
            data={
                "currentPassword": "wrongpass",
                "newPassword": "newpass123",
            },
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {"error": "Current password is incorrect"}

    def test_change_password_with_short_new_password(
        self, client: Client, logged_in_user: User
    ):
        """Check for new password length."""
        response = client.post(
            "/api/profile/password",
            data={
                "currentPassword": "thepassword",
                "newPassword": "123",
            },
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {
            "error": "New password must be at least 8 characters long"
        }

    def test_change_password_unauthenticated(self, client: Client):
        """Anonymous user can not POST /api/profile/password."""
        response = client.post("/api/profile/password", content_type="application/json")

        assert response.status_code == HTTPStatus.FORBIDDEN
