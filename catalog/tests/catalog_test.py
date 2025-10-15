from http import HTTPStatus

import pytest
from django.test import Client

from catalog.models import Product


@pytest.mark.django_db
@pytest.mark.catalog
class TestCatalog:
    """Test suite for GET /api/catalog"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def create_products(self):
        from catalog.models import Category, Product

        cat = Category.objects.create(title="Electronics")

        p1 = Product.objects.create(
            title="Laptop",
            price=1000.00,
            count=10,
            category=cat,
            rating=4.5,
            reviews_count=12,
            free_delivery=True,
        )
        p2 = Product.objects.create(
            title="Mouse",
            price=25.00,
            count=50,
            category=cat,
            rating=3.8,
            reviews_count=8,
            free_delivery=False,
        )

        return [p1, p2]

    def test_get_catalog_returns_200(self, client: Client, create_products):
        """GET /api/catalog returns 200 with paginated list."""
        response = client.get("/api/catalog")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        assert "items" in data
        assert "currentPage" in data
        assert "lastPage" in data

        items = data["items"]
        assert len(items) == 2

        titles = [item["title"] for item in items]
        assert "Laptop" in titles
        assert "Mouse" in titles

    def test_catalog_empty_database(self, client: Client):
        """Test catalog with empty database."""
        response = client.get("/api/catalog")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert data["items"] == []
        assert data["currentPage"] == 1
        assert data["lastPage"] == 1

    # pagination

    def test_catalog_pagination(self, client: Client, create_products):
        """Test that catalog returns paginated results."""
        from catalog.models import Category, Product

        cat = Category.objects.get(title="Electronics")
        for i in range(25):
            Product.objects.create(
                title=f"Product {i}",
                price=100 + i,
                count=10,
                category=cat,
                rating=4.0,
            )

        response = client.get("/api/catalog?limit=10&currentPage=2")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert data["currentPage"] == 2
        assert data["lastPage"] == 3
        assert len(data["items"]) == 10

    def test_catalog_default_pagination(self, client: Client, create_products):
        """Test default pagination settings."""
        response = client.get("/api/catalog")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert data["currentPage"] == 1
        assert len(data["items"]) <= 20

    def test_catalog_invalid_page_returns_empty(self, client: Client, create_products):
        """Test that invalid page number returns empty results."""
        response = client.get("/api/catalog?currentPage=999")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert data["items"] == []
        assert data["currentPage"] == 999

    # filtering

    def test_catalog_filter_by_name(self, client: Client, create_products):
        """Test filtering products by name."""
        response = client.get("/api/catalog?filter[name]=Laptop")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert len(data["items"]) == 1
        assert data["items"][0]["title"] == "Laptop"

    def test_catalog_filter_by_price_range(self, client: Client, create_products):
        """Test filtering products by price range."""
        response = client.get("/api/catalog?filter[minPrice]=20&filter[maxPrice]=500")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert len(data["items"]) == 1
        assert data["items"][0]["title"] == "Mouse"

    def test_catalog_filter_by_free_delivery(self, client: Client, create_products):
        """Test filtering products by free delivery."""
        response = client.get("/api/catalog?filter[freeDelivery]=true")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert len(data["items"]) == 1
        assert data["items"][0]["title"] == "Laptop"

    def test_catalog_filter_by_availability(self, client: Client, create_products):
        """Test filtering products by availability."""
        from catalog.models import Category, Product

        cat = Category.objects.get(title="Electronics")
        Product.objects.create(
            title="Out of stock",
            price=100,
            count=0,
            category=cat,
        )

        response = client.get("/api/catalog?filter[available]=true")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert all(item["count"] > 0 for item in data["items"])

    def test_catalog_filter_by_tags(self, client: Client, create_products):
        """Test filtering products by tags."""
        from catalog.models import Tag

        tag_gaming = Tag.objects.create(name="Gaming")
        tag_budget = Tag.objects.create(name="Budget")

        laptop = Product.objects.get(title="Laptop")
        laptop.tags.add(tag_gaming)

        mouse = Product.objects.get(title="Mouse")
        mouse.tags.add(tag_gaming, tag_budget)

        response = client.get("/api/catalog?tags=1")  # id "Gaming"
        data = response.json()
        assert len(data["items"]) == 2

        response = client.get("/api/catalog?tags=1&tags=2")  # id "Gaming" & "Budget"
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["title"] == "Mouse"

    def test_catalog_filter_by_nonexistent_tag(self, client: Client, create_products):
        """Test filtering by non-existent tag returns empty results."""
        response = client.get("/api/catalog?tags=999")
        data = response.json()

        assert len(data["items"]) == 0

    def test_catalog_filter_by_invalid_tag_id(self, client: Client, create_products):
        """Test filtering by invalid tag ID ignores the filter."""
        response = client.get("/api/catalog?tags=invalid")
        data = response.json()

        assert len(data["items"]) == 2

    # sorting

    def test_catalog_sort_by_price_desc(self, client: Client, create_products):
        """Test sorting products by price descending."""
        response = client.get("/api/catalog?sort=price&sortType=dec")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        prices = [float(item["price"]) for item in data["items"]]

        assert prices == sorted(prices, reverse=True)

    def test_catalog_sort_by_price_asc(self, client: Client, create_products):
        """Test sorting products by price ascending."""
        response = client.get("/api/catalog?sort=price&sortType=inc")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        prices = [float(item["price"]) for item in data["items"]]

        assert prices == sorted(prices)

    def test_catalog_sort_by_rating(self, client: Client, create_products):
        """Test sorting products by rating."""
        response = client.get("/api/catalog?sort=rating&sortType=dec")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        ratings = [float(item["rating"]) for item in data["items"]]

        assert ratings == sorted(ratings, reverse=True)

    # category filtering

    def test_catalog_filter_by_category(self, client: Client, create_products):
        """Test filtering products by category."""
        from catalog.models import Category

        another_cat = Category.objects.create(title="Books")

        response = client.get(f"/api/catalog?category={another_cat.id}")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert len(data["items"]) == 0

    # response structure

    def test_catalog_response_structure(self, client: Client, create_products):
        """Test that catalog response matches expected structure."""
        response = client.get("/api/catalog")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert "items" in data
        assert "currentPage" in data
        assert "lastPage" in data

        product = data["items"][0]
        expected_fields = {
            "id",
            "category",
            "price",
            "count",
            "date",
            "title",
            "description",
            "freeDelivery",
            "images",
            "tags",
            "reviews",
            "rating",
        }
        assert set(product.keys()) == expected_fields

        if product["images"]:
            image = product["images"][0]
            assert set(image.keys()) == {"src", "alt"}
