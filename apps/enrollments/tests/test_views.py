from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apps.accounts.models import UserRole
from apps.catalog.models import Course, Lesson, Module
from apps.enrollments.models import CourseEnrollment, EnrollmentStatus, LessonProgress

UserModel = get_user_model()


class EnrollmentAPITests(APITestCase):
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

    def test_create_enrollment_authenticated(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = reverse("enrollments:enrollment-create")
        data = {"course_id": str(self.course.id)}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CourseEnrollment.objects.filter(user=self.student, course=self.course).count(), 1)

    def test_create_enrollment_unauthenticated(self) -> None:
        url = reverse("enrollments:enrollment-create")
        data = {"course_id": str(self.course.id)}
        response = self.client.post(url, data, format="json")
        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_create_enrollment_unpublished_course(self) -> None:
        unpublished_course = Course.objects.create(title="Unpublished", description="Test", is_published=False)
        self.client.force_authenticate(user=self.student)
        url = reverse("enrollments:enrollment-create")
        data = {"course_id": str(unpublished_course.id)}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_enrollments(self) -> None:
        enrollment = CourseEnrollment.objects.create(
            user=self.student, course=self.course, status=EnrollmentStatus.ACTIVE
        )
        self.client.force_authenticate(user=self.student)
        url = reverse("enrollments:enrollment-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], str(enrollment.id))

    def test_list_enrollments_filtered_by_status(self) -> None:
        CourseEnrollment.objects.create(user=self.student, course=self.course, status=EnrollmentStatus.ACTIVE)
        completed_course = Course.objects.create(title="Completed Course", description="Test", is_published=True)
        CourseEnrollment.objects.create(
            user=self.student, course=completed_course, status=EnrollmentStatus.COMPLETED, final_grade=Decimal(85)
        )
        self.client.force_authenticate(user=self.student)
        url = reverse("enrollments:enrollment-list")
        response = self.client.get(url, {"status": "completed"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["status"], "completed")

    def test_enrollment_detail(self) -> None:
        enrollment = CourseEnrollment.objects.create(
            user=self.student, course=self.course, status=EnrollmentStatus.ACTIVE
        )
        self.client.force_authenticate(user=self.student)
        url = reverse("enrollments:enrollment-detail", kwargs={"enrollment_id": str(enrollment.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(enrollment.id))

    def test_enrollment_detail_other_user(self) -> None:
        other_student = UserModel.objects.create_user(username="other", email="other@test.com", password="testpass123")
        enrollment = CourseEnrollment.objects.create(
            user=self.student, course=self.course, status=EnrollmentStatus.ACTIVE
        )
        self.client.force_authenticate(user=other_student)
        url = reverse("enrollments:enrollment-detail", kwargs={"enrollment_id": str(enrollment.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_enrollment_progress(self) -> None:
        enrollment = CourseEnrollment.objects.create(
            user=self.student, course=self.course, status=EnrollmentStatus.ACTIVE
        )
        LessonProgress.objects.create(
            enrollment=enrollment, lesson=self.lesson, status="not_started", progress_percentage=0
        )
        self.client.force_authenticate(user=self.student)
        url = reverse("enrollments:enrollment-progress", kwargs={"enrollment_id": str(enrollment.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("total", response.data)
        self.assertIn("completed", response.data)

    def test_update_lesson_progress(self) -> None:
        enrollment = CourseEnrollment.objects.create(
            user=self.student, course=self.course, status=EnrollmentStatus.ACTIVE
        )
        progress = LessonProgress.objects.create(
            enrollment=enrollment, lesson=self.lesson, status="not_started", progress_percentage=0
        )
        self.client.force_authenticate(user=self.student)
        url = reverse(
            "enrollments:lesson-progress-update",
            kwargs={"enrollment_id": str(enrollment.id), "lesson_id": str(self.lesson.id)},
        )
        data = {"progress_percentage": 50}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        progress.refresh_from_db()
        self.assertEqual(progress.progress_percentage, 50)
        self.assertEqual(progress.status, "in_progress")
