from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.accounts.models import User, UserRole
from apps.accounts.serializers import LoginSerializer, ProfileUpdateSerializer, RegisterSerializer, UserSerializer


class RegisterSerializerTests(APITestCase):
    UserModel: type["User"]

    def setUp(self) -> None:
        self.UserModel = get_user_model()

    def test_register_serializer_validates_password_match(self) -> None:
        data = {
            "username": "testuser",
            "email": "test@example.com",
            "role": UserRole.STUDENT,
            "password": "password123",
            "password2": "different123",
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)

    def test_register_serializer_creates_user(self) -> None:
        data = {
            "username": "testuser",
            "email": "test@example.com",
            "role": UserRole.STUDENT,
            "password": "password123",
            "password2": "password123",
        }
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertEqual(user.username, "testuser")
        self.assertEqual(user.email, "test@example.com")
        self.assertEqual(user.role, UserRole.STUDENT)


class LoginSerializerTests(APITestCase):
    UserModel: type["User"]

    def setUp(self) -> None:
        self.UserModel = get_user_model()

    def test_login_serializer_validates_credentials(self) -> None:
        self.UserModel.objects.create_user(username="testuser", email="test@example.com", password="password123")
        data = {"username": "testuser", "password": "password123"}
        serializer = LoginSerializer(data=data, context={"request": None})
        self.assertTrue(serializer.is_valid())
        self.assertIn("user", serializer.validated_data)

    def test_login_serializer_rejects_invalid_credentials(self) -> None:
        from rest_framework.exceptions import AuthenticationFailed

        data = {"username": "testuser", "password": "wrongpassword"}
        serializer = LoginSerializer(data=data, context={"request": None})
        with self.assertRaises(AuthenticationFailed):
            serializer.is_valid(raise_exception=True)


class UserSerializerTests(APITestCase):
    UserModel: type["User"]

    def setUp(self) -> None:
        self.UserModel = get_user_model()

    def test_user_serializer_includes_profile(self) -> None:
        user = self.UserModel.objects.create_user(username="testuser", email="test@example.com", password="password123")
        serializer = UserSerializer(user)
        data = serializer.data
        self.assertIn("profile", data)
        self.assertIn("id", data)
        self.assertIn("username", data)
        self.assertIn("email", data)
        self.assertIn("role", data)


class ProfileUpdateSerializerTests(APITestCase):
    UserModel: type["User"]

    def setUp(self) -> None:
        self.UserModel = get_user_model()

    def test_profile_update_serializer_allows_partial_update(self) -> None:
        from apps.accounts.models import UserProfile

        user = self.UserModel.objects.create_user(username="testuser", email="test@example.com", password="password123")
        UserProfile.objects.get_or_create(user=user)
        data = {"display_name": "New Name"}
        serializer = ProfileUpdateSerializer(user.profile, data=data, partial=True)
        self.assertTrue(serializer.is_valid())
        serializer.save()
        user.profile.refresh_from_db()
        self.assertEqual(user.profile.display_name, "New Name")
