from http import HTTPStatus
from io import BytesIO

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client

User = get_user_model()


@pytest.mark.django_db
@pytest.mark.user_profile_avatar
class TestAvatarUpload:
    """Test suite for POST /api/profile/avatar"""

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

    def create_image_file(self) -> SimpleUploadedFile:
        """Create a simple in-memory image file."""
        from PIL import Image

        img_io = BytesIO()
        img = Image.new("RGB", (100, 100), color="red")
        img.save(img_io, "JPEG")
        img_io.seek(0)

        return SimpleUploadedFile(
            "test_avatar.jpg",
            img_io.getvalue(),
            content_type="image/jpeg",
        )

    def test_upload_avatar_success(self, client: Client, logged_in_user: User):
        """Valid avatar image file can bes saved and returned in profile."""
        avatar_file = self.create_image_file()

        response = client.post(
            "/api/profile/avatar",
            data={"avatar": avatar_file},
        )

        assert response.status_code == HTTPStatus.OK
        assert response.json() == {"message": "success"}

        logged_in_user.profile.refresh_from_db()

        assert logged_in_user.profile.avatar is not None
        assert "test_avatar" in logged_in_user.profile.avatar.name

    def test_upload_avatar_invalid_file_type(
        self, client: Client, logged_in_user: User
    ):
        """Non-image file returns 400 Bad Request"""
        text_file = SimpleUploadedFile(
            "document.txt", b"This is not an image.", content_type="text/plain"
        )

        response = client.post("/api/profile/avatar", data={"avatar": text_file})

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {"error": "Only image files are allowed"}

    def test_upload_avatar_unauthenticated(self, client: Client):
        """Anonymous user can't upload. Return 403 Forbidden"""
        response = client.post("/api/profile/avatar")

        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_upload_avatar_no_file(self, client: Client, logged_in_user: User):
        """It can handle no file in request. Return 400 Bad Request"""
        response = client.post("/api/profile/avatar", data={})

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {"error": "No file uploaded"}

    def test_upload_avatar_file_too_large(self, client: Client, logged_in_user: User):
        """File larger than 2MB can't be uploaded. Return 400 Bad Request"""
        large_file = BytesIO(b"x" * (3 * 1024 * 1024))
        large_file.name = "large_avatar.jpg"

        response = client.post(
            "/api/profile/avatar",
            data={"avatar": large_file},
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {"error": "File too large. Maximum size is 2 MB"}
