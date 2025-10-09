import pytest
from django.contrib.auth.models import User

from ..utils import get_display_name


@pytest.mark.user_profile_utils
class TestGetDisplayName:
    """Test suite for get_display_name utility function"""

    @pytest.mark.parametrize(
        "first_name,last_name,username,expected",
        [
            ("John", "Doe", "johndoe", "John Doe"),
            ("", "", "johndoe", "johndoe"),
            ("John", "", "johndoe", "John"),
            ("", "Doe", "johndoe", "Doe"),
            ("  John  ", "  Doe  ", "johndoe", "John     Doe"),
        ],
    )
    def test_get_display_name_variations(
        self, first_name, last_name, username, expected
    ):
        """Test various name combinations using parametrization"""
        user = User(first_name=first_name, last_name=last_name, username=username)
        result = get_display_name(user)

        assert result == expected
