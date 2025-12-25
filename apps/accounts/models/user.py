from typing import Any, ClassVar, cast

from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import UserManager as DjangoUserManager
from django.core.exceptions import ValidationError
from django.db import models

from apps.core import models as core_models


class UserRole(models.TextChoices):
    STUDENT = ("student", "Student")
    INSTRUCTOR = ("instructor", "Instructor")
    REVIEWER = ("reviewer", "Reviewer")
    ADMIN = ("admin", "Admin")


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, username: str, email: str | None, password: str | None, **extra_fields: Any) -> "User":
        if not username:
            raise ValueError("Username must be provided")
        if not email:
            raise ValueError("Email must be provided")
        email = self.normalize_email(email)
        user_model = cast("type[User]", self.model)
        username = user_model.normalize_username(username)
        extra_fields.setdefault("role", UserRole.STUDENT)
        user = user_model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.full_clean()
        user.save(using=self._db)
        return user

    def _create_role_user(
        self, username: str, email: str | None, password: str | None, role: UserRole, **extra_fields: Any
    ) -> "User":
        extra_fields.setdefault("role", role)
        return self._create_user(username, email, password, **extra_fields)

    def create_user(
        self, username: str, email: str | None = None, password: str | None = None, **extra_fields: Any
    ) -> "User":
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(username, email, password, **extra_fields)

    def create_student(
        self, username: str, email: str | None = None, password: str | None = None, **extra_fields: Any
    ) -> "User":
        return self._create_role_user(username, email, password, role=UserRole.STUDENT, **extra_fields)

    def create_instructor(
        self, username: str, email: str | None = None, password: str | None = None, **extra_fields: Any
    ) -> "User":
        extra_fields.setdefault("is_staff", True)
        return self._create_role_user(username, email, password, role=UserRole.INSTRUCTOR, **extra_fields)

    def create_reviewer(
        self, username: str, email: str | None = None, password: str | None = None, **extra_fields: Any
    ) -> "User":
        return self._create_role_user(username, email, password, role=UserRole.REVIEWER, **extra_fields)

    def create_admin(
        self, username: str, email: str | None = None, password: str | None = None, **extra_fields: Any
    ) -> "User":
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", False)
        return self._create_role_user(username, email, password, role=UserRole.ADMIN, **extra_fields)

    def create_superuser(
        self, username: str, email: str | None = None, password: str | None = None, **extra_fields: Any
    ) -> "User":
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", UserRole.ADMIN)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self._create_user(username, email, password, **extra_fields)


class User(core_models.TimeStampedModel, core_models.UUIDPrimaryKeyModel, core_models.SoftDeleteMixin, AbstractUser):
    email = models.EmailField("email address", unique=True)
    role = models.CharField(max_length=20, choices=UserRole.choices, default=UserRole.STUDENT)
    avatar_s3_bucket = models.CharField(max_length=63, blank=True, help_text="Имя S3-бакета для аватара пользователя.")
    avatar_s3_object_key = models.CharField(
        max_length=1024, blank=True, help_text="Ключ объекта в S3 для аватара пользователя."
    )
    objects: ClassVar["DjangoUserManager['User']"] = cast("DjangoUserManager['User']", UserManager())
    REQUIRED_FIELDS = ["email"]
    EMAIL_FIELD = "email"

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ("-created_at",)
        swappable = "AUTH_USER_MODEL"

    def clean(self) -> None:
        super().clean()
        bucket = self.avatar_s3_bucket
        key = self.avatar_s3_object_key
        if bool(bucket) != bool(key):
            raise ValidationError({
                "avatar_s3_bucket": "Необходимо указать и bucket, и object key, или оставить оба поля пустыми.",
                "avatar_s3_object_key": "Необходимо указать и bucket, и object key, или оставить оба поля пустыми.",
            })

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"
