from django.db import models

from apps.core import models as core_models


def avatar_upload_path(instance: "UserProfile", filename: str) -> str:
    return f"avatars/{instance.user.id}/{filename}"


class UserProfile(core_models.TimeStampedModel, core_models.UUIDPrimaryKeyModel, core_models.SoftDeleteMixin):
    user = models.OneToOneField("accounts.User", on_delete=models.CASCADE, related_name="profile")
    display_name = models.CharField(max_length=255, blank=True, help_text="Публичное имя, отображаемое в курсе.")
    bio = models.TextField(blank=True, help_text="Краткое описание пользователя или преподавателя.")
    timezone = models.CharField(
        max_length=50, default="UTC", help_text="Часовой пояс пользователя (например, Europe/Moscow)."
    )
    language = models.CharField(max_length=10, default="en", help_text="Предпочитаемый язык интерфейса.")
    avatar = models.ImageField(upload_to=avatar_upload_path, blank=True, null=True, verbose_name="Аватар")

    class Meta:
        verbose_name = "User profile"
        verbose_name_plural = "User profiles"

    def __str__(self) -> str:
        base_name = self.display_name or self.user.get_full_name() or self.user.username
        return f"Profile of {base_name}"
