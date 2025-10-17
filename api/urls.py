from django.urls import path, include

urlpatterns = [
    path("", include("auth_app.urls")),
    path("", include("user_profile.urls")),
    path("", include("catalog.urls")),
    path("", include("basket.urls")),
    path("", include("orders.urls")),
]
