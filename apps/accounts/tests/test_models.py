from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from rest_framework.test import APITestCase

from apps.accounts.models import User, UserRole


class UserManagerTests(APITestCase):
    UserModel: type["User"]

    def setUp(self) -> None:
        self.UserModel = get_user_model()

    def test_create_user_with_defaults(self) -> None:
        user = self.UserModel.objects.create_user(
            username="student1", email="student1@example.com", password="pass1234"
        )
        self.assertEqual(user.role, UserRole.STUDENT)
        self.assertTrue(user.check_password("pass1234"))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertIsNotNone(user.created_at)

    def test_create_superuser_enforces_flags(self) -> None:
        admin = self.UserModel.objects.create_superuser(
            username="admin", email="admin@example.com", password="pass1234"
        )
        self.assertEqual(admin.role, UserRole.ADMIN)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_avatar_validation_requires_bucket_and_key(self) -> None:
        user = self.UserModel(username="withavatar", email="withavatar@example.com", role=UserRole.INSTRUCTOR)
        user.set_password("pass1234")
        user.avatar_s3_bucket = "media-bucket"
        user.avatar_s3_object_key = ""
        with self.assertRaises(ValidationError):
            user.full_clean()

    def test_string_representation_contains_role(self) -> None:
        user = self.UserModel.objects.create_user(
            username="reviewer", email="reviewer@example.com", password="pass1234", role=UserRole.REVIEWER
        )
        self.assertIn("reviewer", str(user))
        self.assertIn(user.role, str(user))

    def test_create_student_shortcut(self) -> None:
        student = self.UserModel.objects.create_student(
            username="student2", email="student2@example.com", password="pass1234"
        )
        self.assertEqual(student.role, UserRole.STUDENT)
        self.assertFalse(student.is_staff)
        self.assertFalse(student.is_superuser)

    def test_create_instructor_shortcut(self) -> None:
        instructor = self.UserModel.objects.create_instructor(
            username="instructor1", email="instructor1@example.com", password="pass1234"
        )
        self.assertEqual(instructor.role, UserRole.INSTRUCTOR)
        self.assertTrue(instructor.is_staff)
        self.assertFalse(instructor.is_superuser)

    def test_create_reviewer_shortcut(self) -> None:
        reviewer = self.UserModel.objects.create_reviewer(
            username="reviewer2", email="reviewer2@example.com", password="pass1234"
        )
        self.assertEqual(reviewer.role, UserRole.REVIEWER)
        self.assertFalse(reviewer.is_staff)
        self.assertFalse(reviewer.is_superuser)

    def test_create_admin_shortcut(self) -> None:
        admin_user = self.UserModel.objects.create_admin(
            username="admin1", email="admin1@example.com", password="pass1234"
        )
        self.assertEqual(admin_user.role, UserRole.ADMIN)
        self.assertTrue(admin_user.is_staff)
        self.assertFalse(admin_user.is_superuser)

    def test_profile_created_automatically(self) -> None:
        from apps.accounts.models import UserProfile

        user = self.UserModel.objects.create_user(
            username="withprofile", email="withprofile@example.com", password="pass1234"
        )
        self.assertTrue(UserProfile.objects.filter(user=user).exists())
        self.assertEqual(user.profile.user, user)
