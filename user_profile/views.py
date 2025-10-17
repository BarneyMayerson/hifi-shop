from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

from user_profile.utils import get_display_name


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        """Return user profile data."""
        user = request.user
        profile = user.profile
        fullName = get_display_name(user)

        avatar_data = None
        if profile.avatar:
            avatar_data = {
                "src": request.build_absolute_uri(profile.avatar.url),
                "alt": f"{fullName} avatar",
            }

        data = {
            "fullName": fullName,
            "email": user.email,
            "phone": profile.phone,
            "avatar": avatar_data,
        }

        return Response(data, status=status.HTTP_200_OK)

    def post(self, request):
        """Update user profile data."""
        user = request.user
        profile = user.profile

        data = request.data

        full_name = data.get("fullName", "").strip()
        email = data.get("email", "").strip()
        phone = data.get("phone", "").strip()

        if not full_name:
            return Response(
                {"error": "Full name is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not email:
            return Response(
                {"error": "Email is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(full_name) < 2 or len(full_name) > 50:
            return Response(
                {"error": "Full name must be between 2 and 50 characters"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        name_parts = full_name.split(maxsplit=1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        user.first_name = first_name
        user.last_name = last_name
        user.email = email

        profile.phone = phone

        if "avatar" in request.FILES:
            avatar_file = request.FILES["avatar"]
            allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif"]
            if avatar_file.content_type not in allowed_types:
                return Response(
                    {"error": "Only image files are allowed"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            MAX_SIZE = 2 * 1024 * 1024

            if avatar_file.size > MAX_SIZE:
                return Response(
                    {"error": "File too large. Maximum size is 2 MB"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            profile.avatar = avatar_file

        try:
            user.save()
            profile.save()
        except Exception as e:
            return Response(
                {"error": "Failed to save data"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return self.get(request)


class UpdatePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        """Change user password."""

        user = request.user
        data = request.data

        current_password = data.get("currentPassword", "")
        new_password = data.get("newPassword", "")

        if not current_password or not new_password:
            return Response(
                {"error": "Both currentPassword and newPassword are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not user.check_password(current_password):
            return Response(
                {"error": "Current password is incorrect"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(new_password) < 8:
            return Response(
                {"error": "New password must be at least 8 characters long"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(new_password)
        user.save()

        return Response({"message": "success"}, status=status.HTTP_200_OK)


class UploadAvatarView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request: Request) -> Response:
        """Handle avatar upload. Expects file in request.FILES['avatar']."""
        if "avatar" not in request.FILES:
            return Response(
                {"error": "No file uploaded"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        avatar_file = request.FILES["avatar"]

        allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif"]
        if avatar_file.content_type not in allowed_types:
            return Response(
                {"error": "Only image files are allowed"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        MAX_SIZE = 2 * 1024 * 1024
        if avatar_file.size > MAX_SIZE:
            return Response(
                {"error": "File too large. Maximum size is 2 MB"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        profile = request.user.profile
        profile.avatar = avatar_file
        profile.save()

        return Response({"message": "success"}, status=status.HTTP_200_OK)
