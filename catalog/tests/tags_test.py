from http import HTTPStatus

import pytest
from django.test import Client


@pytest.mark.django_db
@pytest.mark.tags
class TestTags:
    """Test suite for GET /api/tags."""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def create_tags(self) -> list:
        """Create test tags"""
        from catalog.models import Tag, Category, Product

        tag_gaming = Tag.objects.create(name="Gaming", priority=1)
        tag_budget = Tag.objects.create(name="Budget", priority=2)
        tag_premium = Tag.objects.create(name="Premium", priority=3)

        cat_electronics = Category.objects.create(title="Electronics")
        cat_books = Category.objects.create(title="Books")

        laptop = Product.objects.create(title="Gaming Laptop", price=1500.00, count=5, category=cat_electronics)
        laptop.tags.add(tag_gaming, tag_premium)

        book = Product.objects.create(title="Programming Book", price=50.00, count=10, category=cat_books)
        book.tags.add(tag_budget)

        return [tag_gaming, tag_budget, tag_premium]

    def test_get_tags_returns_200(self, client: Client, create_tags):
        """GET /api/tags returns 200 with list of tags."""
        response = client.get("/api/tags")

        assert response.status_code == HTTPStatus.OK

    def test_get_tags_structure(self, client: Client, create_tags):
        """Tags response matches Tag schema from Swagger."""
        response = client.get("/api/tags")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert isinstance(data, list)
        assert len(data) == 3

        tag = data[0]
        expected_fields = {"id", "name"}

        assert set(tag.keys()) == expected_fields

    def test_get_tags_data(self, client: Client, create_tags):
        """Tags contain correct data."""
        response = client.get("/api/tags")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        names = [tag["name"] for tag in data]

        assert "Gaming" in names
        assert "Budget" in names
        assert "Premium" in names

        for tag in data:
            assert isinstance(tag["id"], int)
            assert isinstance(tag["name"], str)

    def test_get_tags_ordered_by_priority(self, client: Client, create_tags):
        """Tags are ordered by priority (descending)."""
        response = client.get("/api/tags")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        # Теги должны быть отсортированы по priority (убывание)
        # Premium (priority=3), Gaming (priority=1), Budget (priority=2)
        # Но priority=3 > priority=2 > priority=1, так что порядок: Premium, Budget, Gaming
        expected_order = ["Premium", "Budget", "Gaming"]
        actual_order = [tag["name"] for tag in data]

        assert actual_order == expected_order

    def test_get_tags_filtered_by_category(self, client: Client, create_tags):
        """Tags can be filtered by category."""
        from catalog.models import Category

        cat_electronics = Category.objects.get(title="Electronics")
        response = client.get(f"/api/tags?category={cat_electronics.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        names = [tag["name"] for tag in data]

        assert "Gaming" in names
        assert "Premium" in names
        assert "Budget" not in names

    def test_get_tags_empty_category(self, client: Client, create_tags):
        """Empty category returns all tags."""
        response = client.get("/api/tags?category=")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert len(data) == 3

    def test_get_tags_nonexistent_category(self, client: Client, create_tags):
        """Nonexistent category returns empty list."""
        response = client.get("/api/tags?category=999")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert data == []

    def test_get_tags_empty_database(self, client: Client):
        """Empty database returns empty list."""
        response = client.get("/api/tags")

        assert response.status_code == HTTPStatus.OK
        assert response.json() == []
