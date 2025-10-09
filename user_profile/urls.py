from django.urls import path
from . import views

app_name = "user_profile"

urlpatterns = [
    path("profile", views.ProfileView.as_view(), name="profile"),
    path(
        "profile/password",
        views.UpdatePasswordView.as_view(),
        name="update-password",
    ),
    path(
        "profile/avatar",
        views.UploadAvatarView.as_view(),
        name="upload-avatar",
    ),
]
