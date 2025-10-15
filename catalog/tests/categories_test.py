import shutil
import tempfile
from http import HTTPStatus

import pytest
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import resolve


@pytest.mark.django_db
@pytest.mark.catalog
class TestCategories:
    """Test suite for GET /api/categories"""

    @pytest.fixture
    def client(self) -> Client:
        """Provides a Django test client instance for making requests."""
        return Client()

    @pytest.fixture
    def create_categories(self) -> list:
        """Creates two Category instances for testing. Returns a list of created categories."""
        from catalog.models import Category

        cat_1 = Category.objects.create(title="Receivers & amplifiers")
        cat_2 = Category.objects.create(title="Home speakers")

        return [cat_1, cat_2]

    @pytest.fixture
    def temp_media(self):
        """Creates a temporary media folder and cleans it up after the test."""
        media_temp = tempfile.mkdtemp()
        original_media_root = settings.MEDIA_ROOT
        settings.MEDIA_ROOT = media_temp

        yield media_temp

        shutil.rmtree(media_temp, ignore_errors=True)
        settings.MEDIA_ROOT = original_media_root

    def test_api_categories_route_exists(self) -> None:
        """When URL /api/categories is requested it should resolve to a view."""
        resolved = resolve("/api/categories")

        assert resolved.func is not None

    def test_get_categories_returns_200(
        self, client: Client, create_categories
    ) -> None:
        """GET /api/categories returns 200 with list of categories"""
        response = client.get("/api/categories")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert len(data) == 2

        titles = [item["title"] for item in data]
        expected_titles = ["Home speakers", "Receivers & amplifiers"]

        assert set(titles) == set(expected_titles)

    def test_get_categories_empty_list(self, client: Client) -> None:
        """GET /api/categories returns empty list when no categories exist"""
        response = client.get("/api/categories")

        assert response.status_code == HTTPStatus.OK
        assert response.json() == []

    def test_get_categories_image_field(
        self, client: Client, create_categories, temp_media
    ) -> None:
        """Image field is serialized as { src, alt }"""
        from catalog.models import Category

        simple_image = SimpleUploadedFile(
            name="picture.jpg",
            content=b"image content",
            content_type="image/jpeg",
        )

        category = Category.objects.get(id=1)
        category.image = simple_image
        category.save()
        category.refresh_from_db()

        response = client.get("/api/categories")
        data = response.json()
        category_item = next(el for el in data if el["id"] == 1)

        assert "image" in category_item
        assert category_item["image"]["src"].endswith("/media/categories/picture.jpg")
        assert category_item["image"]["alt"] == f"Image of {category.title}"
