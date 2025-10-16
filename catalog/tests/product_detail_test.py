from http import HTTPStatus

import pytest
from django.test import Client

from catalog.models import Product


@pytest.mark.django_db
@pytest.mark.product
class TestProductDetail:
    """Test suite for GET /api/product/{id}"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def create_product_with_details(self) -> Product:
        """Create a product with full details for testing"""
        from catalog.models import Category, ProductImage, Tag

        cat = Category.objects.create(title="Electronics")

        tag_gaming = Tag.objects.create(name="Gaming")
        tag_budget = Tag.objects.create(name="Budget")

        product = Product.objects.create(
            title="Gaming Laptop",
            description="Powerful gaming laptop",
            full_description="Full description with all details and specifications",
            price=1500.00,
            count=10,
            category=cat,
            free_delivery=True,
            rating=4.7,
            reviews_count=25,
        )

        product.tags.add(tag_gaming, tag_budget)

        ProductImage.objects.create(
            product=product,
            image="products/laptop_1.jpg",
            alt="Front view of gaming laptop",
        )
        ProductImage.objects.create(
            product=product,
            image="products/laptop_2.jpg",
            alt="Side view of gaming laptop",
        )

        return product

    def test_get_product_detail_returns_200(self, client: Client, create_product_with_details):
        """GET /api/product/{id} returns 200 with product details."""
        product = create_product_with_details
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

    def test_get_product_detail_structure(self, client: Client, create_product_with_details):
        """Product detail response matches ProductFull schema from Swagger."""
        product = create_product_with_details
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        expected_fields = {
            "id",
            "category",
            "price",
            "count",
            "date",
            "title",
            "description",
            "fullDescription",
            "freeDelivery",
            "images",
            "tags",
            "reviews",
            "specifications",
            "rating",
        }

        assert set(data.keys()) == expected_fields

    def test_get_product_detail_data_correct(self, client: Client, create_product_with_details):
        """Product detail returns correct data."""
        product = create_product_with_details
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert data["id"] == product.id
        assert data["title"] == "Gaming Laptop"
        assert data["description"] == "Powerful gaming laptop"
        assert data["fullDescription"] == "Full description with all details and specifications"
        assert float(data["price"]) == 1500.00
        assert data["count"] == 10
        assert data["freeDelivery"] == True
        assert float(data["rating"]) == 4.7
        assert data["reviews"] == []

    def test_get_product_detail_images(self, client: Client, create_product_with_details):
        """Product images are included and correctly formatted."""
        product = create_product_with_details
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert len(data["images"]) == 2

        for image in data["images"]:
            assert set(image.keys()) == {"src", "alt"}
            assert "laptop" in image["src"]

    def test_get_product_detail_tags(self, client: Client, create_product_with_details):
        """Product tags are included."""
        product = create_product_with_details
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert isinstance(data["tags"], list)
        assert len(data["tags"]) == 2
        assert "Gaming" in data["tags"]
        assert "Budget" in data["tags"]

    def test_get_nonexistent_product_returns_404(self, client: Client):
        """Nonexistent product ID returns 404."""
        response = client.get("/api/product/999")

        assert response.status_code == HTTPStatus.NOT_FOUND

    def test_get_product_invalid_id_returns_404(self, client: Client):
        """Invalid product ID returns 404."""
        response = client.get("/api/product/invalid")

        assert response.status_code == HTTPStatus.NOT_FOUND

    def test_get_product_detail_category_info(self, client: Client, create_product_with_details):
        """Category field contains category ID."""
        product = create_product_with_details
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert data["category"] == product.category.id

    def test_get_product_detail_reviews_structure(self, client: Client, create_product_with_details):
        """Reviews field has correct structure (empty array for now)."""
        product = create_product_with_details
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert data["reviews"] == []

    def test_get_product_detail_specifications_structure(self, client: Client, create_product_with_details):
        """Specifications field has correct structure (empty array for now)."""
        product = create_product_with_details
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert data["specifications"] == []
