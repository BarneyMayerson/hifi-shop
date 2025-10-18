from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

from .models import Profile


class ProfileInline(admin.StackedInline):
    """
    Inline admin descriptor for Profile model.
    Allows editing Profile in the same view as User.
    """

    model = Profile
    can_delete = False
    verbose_name_plural = "Profiles"


class UserAdmin(BaseUserAdmin):
    """Custom User admin that includes Profile inline."""

    inlines = [ProfileInline]


admin.site.unregister(User)
admin.site.register(User, UserAdmin)
