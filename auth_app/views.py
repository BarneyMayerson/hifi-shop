import json
import re
from functools import wraps
from http import HTTPStatus

from django.contrib.auth import login, get_user_model, authenticate
from django.db import transaction
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response

User = get_user_model()


class SignUpValidator:
    """Validator for registration data."""

    @staticmethod
    def validate_name(name: str) -> tuple[bool, str]:
        if not name:
            return False, "Name is required"

        if len(name) < 4 or len(name) > 20:
            return False, "Name must be between 4 and 20 characters"
        return True, ""

    @staticmethod
    def validate_username(username: str) -> tuple[bool, str]:
        if not username:
            return False, "Username is required"

        if len(username) < 4 or len(username) > 20:
            return False, "Username must be between 4 and 20 characters"

        if not re.match(r"^\w+$", username):
            return False, "Username can only contain letters, digits, and underscore"

        return True, ""

    @staticmethod
    def validate_password(password: str) -> tuple[bool, str]:
        if not password:
            return False, "Password is required"

        if len(password) < 8 or len(password) > 32:
            return False, "Password must be between 8 and 32 characters"

        return True, ""


class UserService:
    """Service for working with users."""

    @staticmethod
    def parse_name(full_name: str) -> tuple[str, str]:
        """Разбивает полное имя на first_name и last_name"""
        name_parts = full_name.strip().split(maxsplit=1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""
        return first_name, last_name

    @staticmethod
    def create_user(username: str, password: str, full_name: str) -> User:
        """Creates a user with an atomic operation."""
        first_name, last_name = UserService.parse_name(full_name)

        with transaction.atomic():
            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=first_name,
                last_name=last_name,
            )

        return user


def parse_json_from_body(view_func):
    """Decorator for parsing JSON from request.body."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        try:
            raw_body = request.body.decode("utf-8")
            if raw_body:
                request.parsed_data = json.loads(raw_body)
            else:
                request.parsed_data = {}
        except (json.JSONDecodeError, UnicodeDecodeError):
            return Response(
                data={"error": "Invalid JSON format"},
                status=HTTPStatus.BAD_REQUEST,
            )
        return view_func(request, *args, **kwargs)

    return wrapper


@api_view(["POST"])
@permission_classes([AllowAny])
@parse_json_from_body
def sign_up(request: Request) -> Response:
    """User registration endpoint."""
    data = getattr(request, "parsed_data", {})
    name = data.get("name", "").strip()
    username = data.get("username", "").strip()
    password = data.get("password", "")

    is_valid, error = SignUpValidator.validate_name(name)
    if not is_valid:
        return Response(data={"error": error}, status=HTTPStatus.BAD_REQUEST)

    is_valid, error = SignUpValidator.validate_username(username)
    if not is_valid:
        return Response(data={"error": error}, status=HTTPStatus.BAD_REQUEST)

    is_valid, error = SignUpValidator.validate_password(password)
    if not is_valid:
        return Response(data={"error": error}, status=HTTPStatus.BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response(
            data={"error": "User already exists"},
            status=HTTPStatus.INTERNAL_SERVER_ERROR,
        )

    try:
        user = UserService.create_user(username, password, name)

        login(request, user)

        return Response(data={"message": "success", "user_id": user.id}, status=HTTPStatus.OK)

    except Exception as e:
        return Response(
            data={"error": "Registration failed"},
            status=HTTPStatus.INTERNAL_SERVER_ERROR,
        )


@api_view(["POST"])
@permission_classes([AllowAny])
@parse_json_from_body
def sign_in(request: Request) -> Response:
    """User sign-in endpoint."""
    data = getattr(request, "parsed_data", {})
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username:
        return Response(
            data={"error": "Username is required"},
            status=HTTPStatus.BAD_REQUEST,
        )

    if not password:
        return Response(
            data={"error": "Password is required"},
            status=HTTPStatus.BAD_REQUEST,
        )

    user = authenticate(request, username=username, password=password)
    if not user:
        return Response(
            data={"error": "Invalid credentials"},
            status=HTTPStatus.INTERNAL_SERVER_ERROR,
        )

    login(request, user)

    return Response(
        data={"message": "success", "user_id": user.id},
        status=HTTPStatus.OK,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def sign_out(request: Request) -> Response:
    """User sign-out endpoint."""
    from django.contrib.auth import logout

    logout(request)

    return Response(
        data={"message": "success"},
        status=HTTPStatus.OK,
    )
