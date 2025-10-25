from datetime import datetime
from http import HTTPStatus

import pytest
from django.test import Client
from django.utils import timezone


@pytest.mark.django_db
@pytest.mark.product_review
class TestProductReviews:
    """Test suite for POST /api/product/{id}/review."""

    @pytest.fixture
    def client(self) -> Client:
        return Client()

    @pytest.fixture
    def create_product_for_reviews(self):
        """Create a product for testing reviews."""
        from catalog.models import Category, Product

        cat = Category.objects.create(title="Electronics")
        product = Product.objects.create(
            title="Test Product",
            description="Test product for reviews",
            price=100.00,
            count=10,
            category=cat,
            rating=0.0,
            reviews_count=0,
        )

        return product

    @pytest.fixture
    def valid_review_data(self):
        """Valid review data for testing."""
        return {
            "author": "Jane Doe",
            "email": "john@example.com",
            "text": "Great product! Very satisfied with the quality.",
            "rate": 5,
        }

    def test_create_review_returns_200(self, client: Client, create_product_for_reviews, valid_review_data):
        """POST /api/product/{id}/review returns 200 with list of all product reviews."""
        product = create_product_for_reviews
        response = client.post(
            f"/api/product/{product.id}/reviews",
            data=valid_review_data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

    def test_create_review_returns_all_reviews(self, client: Client, create_product_for_reviews, valid_review_data):
        """Response contains all reviews for the product."""
        product = create_product_for_reviews
        response = client.post(
            f"/api/product/{product.id}/reviews",
            data=valid_review_data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert isinstance(data, list)
        assert len(data) == 1

        review = data[0]

        assert review["author"] == "Jane Doe"
        assert review["email"] == "john@example.com"
        assert review["text"] == "Great product! Very satisfied with the quality."
        assert review["rate"] == 5
        assert "date" in review

    def test_create_review_updates_product_rating(self, client: Client, create_product_for_reviews, valid_review_data):
        """Product rating and reviews count are updated after review."""
        product = create_product_for_reviews

        assert product.rating == 0.0
        assert product.reviews_count == 0

        response = client.post(
            f"/api/product/{product.id}/reviews",
            data=valid_review_data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

        product.refresh_from_db()

        assert product.rating == 5.0
        assert product.reviews_count == 1

    def test_create_multiple_reviews_updates_average_rating(self, client: Client, create_product_for_reviews):
        """Multiple reviews calculate correct average rating."""
        product = create_product_for_reviews

        client.post(
            f"/api/product/{product.id}/reviews",
            data={"author": "User 1", "email": "user1@example.com", "text": "Excellent!", "rate": 5},
            content_type="application/json",
        )
        client.post(
            f"/api/product/{product.id}/reviews",
            data={"author": "User 2", "email": "user2@example.com", "text": "Good but could be better", "rate": 3},
            content_type="application/json",
        )
        product.refresh_from_db()

        assert product.rating == 4.0  # (5 + 3) / 2 = 4.0
        assert product.reviews_count == 2

    def test_create_review_nonexistent_product_returns_404(self, client: Client, valid_review_data):
        """Review for nonexistent product returns 404."""
        response = client.post("/api/product/999/reviews", data=valid_review_data, content_type="application/json")

        assert response.status_code == HTTPStatus.NOT_FOUND

    def test_create_review_invalid_rate_too_low(self, client: Client, create_product_for_reviews):
        """Rate below 1 returns validation error."""
        product = create_product_for_reviews
        response = client.post(
            f"/api/product/{product.id}/reviews",
            data={
                "author": "Test User",
                "email": "test@example.com",
                "text": "Review text",
                "rate": 0,  # too low
            },
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST

    def test_create_review_invalid_rate_too_high(self, client: Client, create_product_for_reviews):
        """Rate above 5 returns validation error."""
        product = create_product_for_reviews
        response = client.post(
            f"/api/product/{product.id}/reviews",
            data={
                "author": "Test User",
                "email": "test@example.com",
                "text": "Review text",
                "rate": 6,  # Invalid - too high
            },
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST

    def test_create_review_invalid_email(self, client: Client, create_product_for_reviews):
        """Invalid email returns validation error."""
        product = create_product_for_reviews
        response = client.post(
            f"/api/product/{product.id}/reviews",
            data={"author": "Test User", "email": "invalid-email", "text": "Review text", "rate": 5},  # Invalid email
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST

    def test_create_review_missing_required_fields(self, client: Client, create_product_for_reviews):
        """Missing required fields return validation error."""
        product = create_product_for_reviews

        # Missing author
        response = client.post(
            f"/api/product/{product.id}/reviews",
            data={"email": "test@example.com", "text": "Review text", "rate": 5},
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST

    def test_review_date_auto_generated(self, client: Client, create_product_for_reviews, valid_review_data):
        """Review date is automatically generated."""
        product = create_product_for_reviews

        before_request = timezone.now()
        response = client.post(
            f"/api/product/{product.id}/reviews",
            data=valid_review_data,
            content_type="application/json",
        )
        after_request = timezone.now()

        assert response.status_code == HTTPStatus.OK
        data = response.json()

        review = data[0]
        assert "date" in review

        review_date = datetime.fromisoformat(review["date"].replace("Z", "+00:00"))
        assert before_request <= review_date <= after_request

    def test_review_structure_matches_schema(self, client: Client, create_product_for_reviews, valid_review_data):
        """Review response matches Review schema from Swagger."""
        product = create_product_for_reviews
        response = client.post(
            f"/api/product/{product.id}/reviews",
            data=valid_review_data,
            content_type="application/json",
        )

        assert response.status_code == HTTPStatus.OK

        data = response.json()
        review = data[0]
        expected_fields = {"author", "email", "text", "rate", "date"}

        assert set(review.keys()) == expected_fields

    def test_product_detail_includes_reviews_after_creation(
        self, client: Client, create_product_for_reviews, valid_review_data
    ):
        """Product detail endpoint includes created reviews."""
        product = create_product_for_reviews
        client.post(f"/api/product/{product.id}/reviews", data=valid_review_data, content_type="application/json")
        response = client.get(f"/api/product/{product.id}")

        assert response.status_code == HTTPStatus.OK

        data = response.json()

        assert len(data["reviews"]) == 1
        assert data["reviews"][0]["author"] == "Jane Doe"
