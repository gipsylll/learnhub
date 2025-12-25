from uuid import uuid4

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apps.accounts.models import UserRole
from apps.catalog.models import Course, Lesson, Module
from apps.enrollments.models import CourseEnrollment, EnrollmentStatus, LessonProgress

UserModel = get_user_model()


class LessonProgressViewTests(APITestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.student = UserModel.objects.create_user(
            username="student", email="student@test.com", password="testpass123", role=UserRole.STUDENT
        )
        self.instructor = UserModel.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(
            title="Test Course", description="Test Description", instructor=self.instructor, is_published=True
        )
        self.module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        self.lesson = Lesson.objects.create(
            module=self.module, title="Test Lesson", order_number=1, duration_minutes=30
        )
        self.enrollment = CourseEnrollment.objects.create(
            user=self.student, course=self.course, status=EnrollmentStatus.ACTIVE
        )
        LessonProgress.objects.create(
            enrollment=self.enrollment, lesson=self.lesson, status="not_started", progress_percentage=0
        )

    def test_update_lesson_progress_invalid_uuid(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = f"/api/enrollments/invalid/lessons/{self.lesson.id}/progress/"
        response = self.client.patch(url, {"progress_percentage": 50}, format="json")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_lesson_progress_missing_percentage(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = reverse(
            "enrollments:lesson-progress-update",
            kwargs={"enrollment_id": str(self.enrollment.id), "lesson_id": str(self.lesson.id)},
        )
        response = self.client.patch(url, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_lesson_progress_invalid_percentage_type(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = reverse(
            "enrollments:lesson-progress-update",
            kwargs={"enrollment_id": str(self.enrollment.id), "lesson_id": str(self.lesson.id)},
        )
        response = self.client.patch(url, {"progress_percentage": "not a number"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_lesson_progress_invalid_status(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = reverse(
            "enrollments:lesson-progress-update",
            kwargs={"enrollment_id": str(self.enrollment.id), "lesson_id": str(self.lesson.id)},
        )
        response = self.client.patch(url, {"progress_percentage": 50, "status": "invalid_status"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_lesson_progress_nonexistent_enrollment(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = reverse(
            "enrollments:lesson-progress-update",
            kwargs={"enrollment_id": str(uuid4()), "lesson_id": str(self.lesson.id)},
        )
        response = self.client.patch(url, {"progress_percentage": 50}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_lesson_progress_nonexistent_lesson(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = reverse(
            "enrollments:lesson-progress-update",
            kwargs={"enrollment_id": str(self.enrollment.id), "lesson_id": str(uuid4())},
        )
        response = self.client.patch(url, {"progress_percentage": 50}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_lesson_progress_other_user_enrollment(self) -> None:
        other_student = UserModel.objects.create_user(
            username="other", email="other@test.com", password="testpass123", role=UserRole.STUDENT
        )
        self.client.force_authenticate(user=other_student)
        url = reverse(
            "enrollments:lesson-progress-update",
            kwargs={"enrollment_id": str(self.enrollment.id), "lesson_id": str(self.lesson.id)},
        )
        response = self.client.patch(url, {"progress_percentage": 50}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_instructor_can_update_any_student_progress(self) -> None:
        self.client.force_authenticate(user=self.instructor)
        url = reverse(
            "enrollments:lesson-progress-update",
            kwargs={"enrollment_id": str(self.enrollment.id), "lesson_id": str(self.lesson.id)},
        )
        response = self.client.patch(url, {"progress_percentage": 75}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        progress = LessonProgress.objects.get(enrollment=self.enrollment, lesson=self.lesson)
        self.assertEqual(progress.progress_percentage, 75)

    def test_update_progress_with_status(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = reverse(
            "enrollments:lesson-progress-update",
            kwargs={"enrollment_id": str(self.enrollment.id), "lesson_id": str(self.lesson.id)},
        )
        response = self.client.patch(url, {"progress_percentage": 100, "status": "completed"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        progress = LessonProgress.objects.get(enrollment=self.enrollment, lesson=self.lesson)
        self.assertEqual(progress.progress_percentage, 100)
        self.assertEqual(progress.status, "completed")


class EnrollmentProgressViewTests(APITestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.student = UserModel.objects.create_user(
            username="student", email="student@test.com", password="testpass123", role=UserRole.STUDENT
        )
        self.instructor = UserModel.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(
            title="Test Course", description="Test Description", instructor=self.instructor, is_published=True
        )
        self.module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        self.lesson = Lesson.objects.create(
            module=self.module, title="Test Lesson", order_number=1, duration_minutes=30
        )
        self.enrollment = CourseEnrollment.objects.create(
            user=self.student, course=self.course, status=EnrollmentStatus.ACTIVE
        )
        LessonProgress.objects.create(
            enrollment=self.enrollment, lesson=self.lesson, status="not_started", progress_percentage=0
        )

    def test_get_progress_invalid_uuid(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = "/api/enrollments/invalid/progress/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_get_progress_nonexistent_enrollment(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = reverse("enrollments:enrollment-progress", kwargs={"enrollment_id": str(uuid4())})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_progress_other_user_enrollment(self) -> None:
        other_student = UserModel.objects.create_user(
            username="other", email="other@test.com", password="testpass123", role=UserRole.STUDENT
        )
        self.client.force_authenticate(user=other_student)
        url = reverse("enrollments:enrollment-progress", kwargs={"enrollment_id": str(self.enrollment.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_instructor_can_view_any_student_progress(self) -> None:
        self.client.force_authenticate(user=self.instructor)
        url = reverse("enrollments:enrollment-progress", kwargs={"enrollment_id": str(self.enrollment.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("total", response.data)
        self.assertIn("completed", response.data)
