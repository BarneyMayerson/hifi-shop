from datetime import date
from http import HTTPStatus

import pytest
from django.test import Client


@pytest.mark.django_db
@pytest.mark.sales
class TestSales:
    """Test suite for GET /api/sales"""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def create_sales_products(self) -> list:
        """Create product with sales."""
        from catalog.models import Category, Product, ProductImage, Sale

        cat = Category.objects.create(title="Electronics")

        products = [
            Product.objects.create(
                title="Product with 50% Sale",
                price=1000.00,
                count=10,
                category=cat,
                rating=4.5,
                reviews_count=30,
                free_delivery=True,
            ),
            Product.objects.create(
                title="Product with 30% Sale",
                price=500.00,
                count=15,
                category=cat,
                rating=4.2,
                reviews_count=25,
                free_delivery=False,
            ),
            Product.objects.create(
                title="Product without Sale",
                price=300.00,
                count=20,
                category=cat,
                rating=4.0,
                reviews_count=15,
                free_delivery=True,
            ),
        ]

        today = date.today()

        Sale.objects.create(
            product=products[0],
            sale_price=500.00,  # 50%
            date_from=today.replace(month=1, day=1),  # 01-01
            date_to=today.replace(month=12, day=31),  # 12-31
        )
        Sale.objects.create(
            product=products[1],
            sale_price=350.00,  # 30%
            date_from=today.replace(month=1, day=1),
            date_to=today.replace(month=12, day=31),
        )

        for product in products:
            ProductImage.objects.create(
                product=product,
                image=f"products/{product.id}.jpg",
                alt=f"Image for {product.title}",
            )

        return products

    def test_get_sales_returns_200(self, client: Client, create_sales_products):
        """GET /api/sales returns 200 with paginated list of sale items"""
        response = client.get("/api/sales")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert "items" in data
        assert "currentPage" in data
        assert "lastPage" in data

    def test_sales_only_include_discounted_products(
        self, client: Client, create_sales_products
    ):
        """Only products with active sales are returned."""
        response = client.get("/api/sales")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        items = data["items"]
        assert len(items) == 2

        titles = [item["title"] for item in items]
        assert "Product with 50% Sale" in titles
        assert "Product with 30% Sale" in titles
        assert "Product without Sale" not in titles

    def test_sales_response_structure(self, client: Client, create_sales_products):
        """Sales response matches SaleItem schema from Swagger."""
        response = client.get("/api/sales")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        items = data["items"]

        if items:
            sale_item = items[0]
            expected_fields = {
                "id",
                "price",
                "salePrice",
                "dateFrom",
                "dateTo",
                "title",
                "images",
            }

            assert set(sale_item.keys()) == expected_fields

    def test_sales_prices_correct(self, client: Client, create_sales_products):
        """Sale prices are correctly calculated and displayed."""
        response = client.get("/api/sales")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        items = data["items"]

        product_50 = next(
            item for item in items if item["title"] == "Product with 50% Sale"
        )

        assert float(product_50["price"]) == 1000.00
        assert float(product_50["salePrice"]) == 500.00

        product_30 = next(
            item for item in items if item["title"] == "Product with 30% Sale"
        )

        assert float(product_30["price"]) == 500.00
        assert float(product_30["salePrice"]) == 350.00

    def test_sales_dates_format(self, client: Client, create_sales_products):
        """Sale dates are in correct format (MM-DD)."""
        response = client.get("/api/sales")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        items = data["items"]

        if items:
            sale_item = items[0]
            assert len(sale_item["dateFrom"]) == 5  # "01-01"
            assert len(sale_item["dateTo"]) == 5  # "12-31"
            assert sale_item["dateFrom"].count("-") == 1
            assert sale_item["dateTo"].count("-") == 1

    def test_sales_empty_result(self, client: Client):
        """
        Test when no active sales exist
        """
        response = client.get("/api/sales")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert data["items"] == []
        assert data["currentPage"] == 1
        assert data["lastPage"] == 1

    def test_sales_only_active_sales(self, client: Client, create_sales_products):
        """Only active sales (within date range) are included."""
        from catalog.models import Sale, Product, Category
        from datetime import date

        # Create a product with expired sale period
        cat = Category.objects.create(title="Books")
        expired_product = Product.objects.create(
            title="Expired Sale Product",
            price=200.00,
            count=5,
            category=cat,
            rating=4.0,
        )
        Sale.objects.create(
            product=expired_product,
            sale_price=100.00,
            date_from=date(2024, 1, 1),
            date_to=date(2024, 12, 31),
        )

        response = client.get("/api/sales")

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        titles = [item["title"] for item in data["items"]]

        assert "Expired Sale Product" not in titles

    def test_sales_pagination(self, client: Client, create_sales_products):
        """Sales support pagination."""
        from catalog.models import Category, Product, Sale

        cat = Category.objects.get(title="Electronics")

        for i in range(15):
            product = Product.objects.create(
                title=f"Sale Product {i}",
                price=100 + i,
                count=10,
                category=cat,
                rating=4.0,
            )
            Sale.objects.create(
                product=product,
                sale_price=50 + i,
                date_from=date(2025, 1, 1),
                date_to=date(2025, 12, 31),
            )

        response = client.get("/api/sales?limit=5&currentPage=2")

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        assert data["currentPage"] == 2
        assert len(data["items"]) == 5
