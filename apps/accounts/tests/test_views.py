from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apps.accounts.models import User, UserRole


class UserAPITests(APITestCase):
    UserModel: type["User"]
    api_client: APIClient

    def setUp(self) -> None:
        self.UserModel = get_user_model()
        self.api_client = APIClient()

    def test_register_endpoint_creates_user(self) -> None:
        payload = {
            "username": "apiuser",
            "email": "apiuser@example.com",
            "role": UserRole.STUDENT,
            "password": "StrongPass123",
            "password2": "StrongPass123",
        }
        response = self.api_client.post(reverse("accounts:register"), data=payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        body = response.json()
        self.assertEqual(body["user"]["username"], "apiuser")
        self.assertIn("profile", body["user"])
        self.assertTrue(self.UserModel.objects.filter(username="apiuser").exists())

    def test_register_endpoint_rejects_duplicate_username(self) -> None:
        self.UserModel.objects.create_user(username="existing", email="existing@example.com", password="pass1234")
        payload = {
            "username": "existing",
            "email": "new@example.com",
            "role": UserRole.STUDENT,
            "password": "StrongPass123",
            "password2": "StrongPass123",
        }
        response = self.api_client.post(reverse("accounts:register"), data=payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_endpoint_rejects_duplicate_email(self) -> None:
        self.UserModel.objects.create_user(username="existing", email="existing@example.com", password="pass1234")
        payload = {
            "username": "newuser",
            "email": "existing@example.com",
            "role": UserRole.STUDENT,
            "password": "StrongPass123",
            "password2": "StrongPass123",
        }
        response = self.api_client.post(reverse("accounts:register"), data=payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_endpoint_rejects_mismatched_passwords(self) -> None:
        payload = {
            "username": "newuser",
            "email": "newuser@example.com",
            "role": UserRole.STUDENT,
            "password": "StrongPass123",
            "password2": "DifferentPass123",
        }
        response = self.api_client.post(reverse("accounts:register"), data=payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_endpoint_returns_user_data(self) -> None:
        user = self.UserModel.objects.create_user(
            username="apilogin", email="apilogin@example.com", password="StrongPass123"
        )
        response = self.api_client.post(
            reverse("accounts:login"), data={"username": "apilogin", "password": "StrongPass123"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertEqual(body["user"]["id"], str(user.pk))

    def test_login_endpoint_rejects_invalid_credentials(self) -> None:
        response = self.api_client.post(
            reverse("accounts:login"), data={"username": "nouser", "password": "StrongPass123"}, format="json"
        )
        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))
        self.assertIn("detail", response.json() or {})

    def test_login_endpoint_rejects_inactive_user(self) -> None:
        user = self.UserModel.objects.create_user(
            username="inactive", email="inactive@example.com", password="StrongPass123"
        )
        user.is_active = False
        user.save()
        response = self.api_client.post(
            reverse("accounts:login"), data={"username": "inactive", "password": "StrongPass123"}, format="json"
        )
        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))
        self.assertIn("detail", response.json() or {})

    def test_profile_requires_authentication(self) -> None:
        response = self.api_client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_profile_get_returns_user_info(self) -> None:
        user = self.UserModel.objects.create_user(
            username="profileuser", email="profileuser@example.com", password="StrongPass123"
        )
        self.api_client.force_authenticate(user=user)
        response = self.api_client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["user"]["username"], "profileuser")

    def test_profile_patch_updates_display_name(self) -> None:
        user = self.UserModel.objects.create_user(
            username="profileedit", email="profileedit@example.com", password="StrongPass123"
        )
        self.api_client.force_authenticate(user=user)
        response = self.api_client.patch(
            reverse("accounts:profile"), data={"display_name": "New Display Name"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertEqual(user.profile.display_name, "New Display Name")

    def test_profile_patch_updates_bio(self) -> None:
        user = self.UserModel.objects.create_user(
            username="profilebio", email="profilebio@example.com", password="StrongPass123"
        )
        self.api_client.force_authenticate(user=user)
        response = self.api_client.patch(reverse("accounts:profile"), data={"bio": "Test bio"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertEqual(user.profile.bio, "Test bio")

    def test_profile_patch_updates_timezone(self) -> None:
        user = self.UserModel.objects.create_user(
            username="profiletz", email="profiletz@example.com", password="StrongPass123"
        )
        self.api_client.force_authenticate(user=user)
        response = self.api_client.patch(reverse("accounts:profile"), data={"timezone": "Europe/Moscow"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertEqual(user.profile.timezone, "Europe/Moscow")
