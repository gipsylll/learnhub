from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.accounts.models import User
from apps.catalog.models import Course, Lesson, Module
from apps.enrollments.models import CourseEnrollment, EnrollmentStatus, LessonProgress, LessonProgressStatus


class CourseEnrollmentModelTest(TestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(username="testuser", email="test@example.com", password="testpass123")
        self.course = Course.objects.create(title="Test Course", description="Test Description", is_published=True)

    def test_create_enrollment(self) -> None:
        enrollment = CourseEnrollment.objects.create(user=self.user, course=self.course, status=EnrollmentStatus.ACTIVE)
        self.assertEqual(enrollment.user, self.user)
        self.assertEqual(enrollment.course, self.course)
        self.assertEqual(enrollment.status, EnrollmentStatus.ACTIVE)
        self.assertIsNotNone(enrollment.enrolled_at)

    def test_unique_user_course_constraint(self) -> None:
        CourseEnrollment.objects.create(user=self.user, course=self.course, status=EnrollmentStatus.ACTIVE)
        with self.assertRaises(Exception):
            CourseEnrollment.objects.create(user=self.user, course=self.course, status=EnrollmentStatus.ACTIVE)

    def test_final_grade_validation(self) -> None:
        enrollment = CourseEnrollment.objects.create(user=self.user, course=self.course, status=EnrollmentStatus.ACTIVE)
        enrollment.final_grade = Decimal(150)
        with self.assertRaises(ValidationError):
            enrollment.full_clean()
        enrollment.final_grade = Decimal(-10)
        with self.assertRaises(ValidationError):
            enrollment.full_clean()
        enrollment.final_grade = Decimal("85.5")
        enrollment.full_clean()

    def test_completed_status_requires_grade(self) -> None:
        enrollment = CourseEnrollment.objects.create(
            user=self.user, course=self.course, status=EnrollmentStatus.COMPLETED
        )
        enrollment.final_grade = None
        with self.assertRaises(ValidationError):
            enrollment.full_clean()


class LessonProgressModelTest(TestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(username="testuser", email="test@example.com", password="testpass123")
        self.course = Course.objects.create(title="Test Course", description="Test Description", is_published=True)
        self.module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        self.lesson = Lesson.objects.create(
            module=self.module, title="Test Lesson", order_number=1, duration_minutes=30
        )
        self.enrollment = CourseEnrollment.objects.create(
            user=self.user, course=self.course, status=EnrollmentStatus.ACTIVE
        )

    def test_create_lesson_progress(self) -> None:
        progress = LessonProgress.objects.create(
            enrollment=self.enrollment,
            lesson=self.lesson,
            status=LessonProgressStatus.NOT_STARTED,
            progress_percentage=0,
        )
        self.assertEqual(progress.enrollment, self.enrollment)
        self.assertEqual(progress.lesson, self.lesson)
        self.assertEqual(progress.status, LessonProgressStatus.NOT_STARTED)
        self.assertEqual(progress.progress_percentage, 0)

    def test_unique_enrollment_lesson_constraint(self) -> None:
        LessonProgress.objects.create(
            enrollment=self.enrollment, lesson=self.lesson, status=LessonProgressStatus.NOT_STARTED
        )
        with self.assertRaises(Exception):
            LessonProgress.objects.create(
                enrollment=self.enrollment, lesson=self.lesson, status=LessonProgressStatus.NOT_STARTED
            )

    def test_progress_percentage_validation(self) -> None:
        progress = LessonProgress.objects.create(
            enrollment=self.enrollment, lesson=self.lesson, status=LessonProgressStatus.NOT_STARTED
        )
        progress.progress_percentage = 150
        with self.assertRaises(ValidationError):
            progress.full_clean()

    def test_completed_status_requires_100_percent(self) -> None:
        progress = LessonProgress.objects.create(
            enrollment=self.enrollment,
            lesson=self.lesson,
            status=LessonProgressStatus.COMPLETED,
            progress_percentage=50,
        )
        with self.assertRaises(ValidationError):
            progress.full_clean()
