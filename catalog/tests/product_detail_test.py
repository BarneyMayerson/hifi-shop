from datetime import timedelta
from http import HTTPStatus

import pytest
from django.test import Client
from django.utils import timezone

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

    @pytest.fixture
    def create_product_with_sale(self) -> Product:
        """Create a product with an active sale"""
        from catalog.models import Category, Sale

        cat = Category.objects.create(title="Electronics")

        product = Product.objects.create(
            title="Smartphone",
            description="Latest smartphone",
            full_description="Full smartphone description",
            price=1000.00,
            count=5,
            category=cat,
            free_delivery=False,
            rating=4.5,
            reviews_count=15,
        )

        today = timezone.now().date()
        Sale.objects.create(
            product=product,
            sale_price=799.00,
            date_from=today - timedelta(days=1),
            date_to=today + timedelta(days=7),
        )

        return product

    @pytest.fixture
    def create_product_with_expired_sale(self) -> Product:
        """Create a product with an expired sale"""
        from catalog.models import Category, Sale

        cat = Category.objects.create(title="Electronics")

        product = Product.objects.create(
            title="Tablet",
            description="Old tablet",
            full_description="Tablet description",
            price=500.00,
            count=3,
            category=cat,
            free_delivery=True,
            rating=4.0,
            reviews_count=8,
        )

        today = timezone.now().date()
        Sale.objects.create(
            product=product,
            sale_price=299.00,
            date_from=today - timedelta(days=10),
            date_to=today - timedelta(days=1),
        )

        return product

    @pytest.fixture
    def create_product_with_specifications(self) -> Product:
        """Create a product with specifications for testing"""
        from catalog.models import Category, Specification

        cat = Category.objects.create(title="Electronics")

        product = Product.objects.create(
            title="Smartphone",
            description="Latest smartphone",
            full_description="Full smartphone description",
            price=1000.00,
            count=5,
            category=cat,
            free_delivery=False,
            rating=4.5,
            reviews_count=15,
        )

        Specification.objects.create(product=product, name="Color", value="Black")
        Specification.objects.create(product=product, name="Storage", value="128GB")
        Specification.objects.create(product=product, name="RAM", value="8GB")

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

        tag_names = [tag["name"] for tag in data["tags"]]

        assert "Gaming" in tag_names
        assert "Budget" in tag_names

        for tag in data["tags"]:
            assert set(tag.keys()) == {"id", "name"}
            assert isinstance(tag["id"], int)
            assert isinstance(tag["name"], str)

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

    def test_get_product_with_active_sale_shows_sale_price(self, client: Client, create_product_with_sale):
        """Product with active sale should show sale price instead of regular price."""
        product = create_product_with_sale
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert float(data["price"]) == 799.00  # sale price
        assert float(data["price"]) != 1000.00  # not regular price

    def test_get_product_with_expired_sale_shows_regular_price(self, client: Client, create_product_with_expired_sale):
        """Product with expired sale should show regular price."""
        product = create_product_with_expired_sale
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert float(data["price"]) == 500.00  # regular price
        assert float(data["price"]) != 299.00  # not expired sale price

    def test_get_product_without_sale_shows_regular_price(self, client: Client, create_product_with_details):
        """Product without any sale should show regular price."""
        product = create_product_with_details
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert float(data["price"]) == 1500.00  # regular price

    def test_get_product_detail_specifications(self, client: Client, create_product_with_specifications):
        """Product specifications are included and correctly formatted."""
        product = create_product_with_specifications
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert isinstance(data["specifications"], list)
        assert len(data["specifications"]) == 3

        for spec in data["specifications"]:
            assert set(spec.keys()) == {"name", "value"}
            assert isinstance(spec["name"], str)
            assert isinstance(spec["value"], str)

        spec_names = [spec["name"] for spec in data["specifications"]]
        spec_values = [spec["value"] for spec in data["specifications"]]

        assert "Color" in spec_names
        assert "Storage" in spec_names
        assert "RAM" in spec_names
        assert "Black" in spec_values
        assert "128GB" in spec_values
        assert "8GB" in spec_values
