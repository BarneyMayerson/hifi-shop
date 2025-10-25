from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("categories", views.CategoriesView.as_view(), name="categories"),
    path("catalog", views.CatalogListView.as_view(), name="catalog"),
    path("products/popular", views.PopularProductsView.as_view(), name="popular-products"),
    path("products/limited", views.LimitedProductsView.as_view(), name="limited-products"),
    path("banners", views.BannersView.as_view(), name="banners"),
    path("sales", views.SalesView.as_view(), name="sales"),
    path("product/<int:id>", views.ProductDetailView.as_view(), name="product-detail"),
    path("product/<int:id>/reviews", views.ProductReviewView.as_view(), name="product-review"),
    path("tags", views.TagsView.as_view(), name="tags"),
]
