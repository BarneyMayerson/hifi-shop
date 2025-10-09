from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    name = models.CharField(verbose_name="Name", max_length=50)
    phone = models.CharField(verbose_name="Phone", max_length=20, blank=True)
    avatar = models.ImageField(
        verbose_name="Avatar",
        upload_to="profiles/avatars/",
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"

    def __str__(self):
        return self.name
