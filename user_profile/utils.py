from django.contrib.auth.models import User


def get_display_name(user: User) -> str:
    full_name = user.get_full_name()

    return full_name if full_name else user.username
