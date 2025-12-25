from decimal import Decimal

from django.test import TestCase

from apps.accounts.models import User
from apps.catalog.models import Course, CoursePrerequisite, Lesson, Module
from apps.enrollments.models import CourseEnrollment, EnrollmentStatus, LessonProgress, LessonProgressStatus
from apps.enrollments.services.enrollment import EnrollmentService
from apps.enrollments.services.progress import ProgressService


class EnrollmentServiceTest(TestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(username="testuser", email="test@example.com", password="testpass123")
        self.course1 = Course.objects.create(title="Course 1", description="Description 1", is_published=True)
        self.course2 = Course.objects.create(title="Course 2", description="Description 2", is_published=True)
        self.service = EnrollmentService()

    def test_enroll_user_success(self) -> None:
        from apps.catalog.models import Lesson, Module

        module = Module.objects.create(course=self.course1, title="Module 1", order_number=1)
        Lesson.objects.create(module=module, title="Lesson 1", order_number=1, duration_minutes=30)
        enrollment = self.service.enroll_user(self.user, self.course1)
        self.assertEqual(enrollment.user, self.user)
        self.assertEqual(enrollment.course, self.course1)
        self.assertEqual(enrollment.status, EnrollmentStatus.ACTIVE)
        self.assertTrue(LessonProgress.objects.filter(enrollment=enrollment).exists())

    def test_enroll_user_unpublished_course(self) -> None:
        unpublished_course = Course.objects.create(title="Unpublished", description="Test", is_published=False)
        with self.assertRaises(ValueError):
            self.service.enroll_user(self.user, unpublished_course)

    def test_enroll_user_duplicate(self) -> None:
        self.service.enroll_user(self.user, self.course1)
        with self.assertRaises(ValueError):
            self.service.enroll_user(self.user, self.course1)

    def test_enroll_user_with_prerequisites(self) -> None:
        from apps.catalog.models import Lesson, Module

        module1 = Module.objects.create(course=self.course1, title="Module 1", order_number=1)
        Lesson.objects.create(module=module1, title="Lesson 1", order_number=1, duration_minutes=30)
        module2 = Module.objects.create(course=self.course2, title="Module 1", order_number=1)
        Lesson.objects.create(module=module2, title="Lesson 1", order_number=1, duration_minutes=30)
        CoursePrerequisite.objects.create(course=self.course2, required_course=self.course1)
        with self.assertRaises(ValueError):
            self.service.enroll_user(self.user, self.course2)
        enrollment1 = self.service.enroll_user(self.user, self.course1)
        self.service.update_enrollment_status(enrollment1, EnrollmentStatus.COMPLETED, final_grade=Decimal(85))
        enrollment2 = self.service.enroll_user(self.user, self.course2)
        self.assertEqual(enrollment2.status, EnrollmentStatus.ACTIVE)

    def test_update_enrollment_status(self) -> None:
        enrollment = self.service.enroll_user(self.user, self.course1)
        updated = self.service.update_enrollment_status(enrollment, EnrollmentStatus.COMPLETED, final_grade=Decimal(90))
        self.assertEqual(updated.status, EnrollmentStatus.COMPLETED)
        self.assertEqual(updated.final_grade, Decimal(90))
        self.assertIsNotNone(updated.completed_at)

    def test_calculate_final_grade(self) -> None:
        from apps.catalog.models import Lesson, Module

        module = Module.objects.create(course=self.course1, title="Module 1", order_number=1)
        lesson1 = Lesson.objects.create(module=module, title="Lesson 1", order_number=1, duration_minutes=30)
        lesson2 = Lesson.objects.create(module=module, title="Lesson 2", order_number=2, duration_minutes=60)
        enrollment = self.service.enroll_user(self.user, self.course1)
        progress1 = LessonProgress.objects.get(enrollment=enrollment, lesson=lesson1)
        progress1.progress_percentage = 100
        progress1.save()
        progress2 = LessonProgress.objects.get(enrollment=enrollment, lesson=lesson2)
        progress2.progress_percentage = 50
        progress2.save()
        grade = self.service.calculate_final_grade(enrollment)
        expected = (100 * 30 + 50 * 60) / (30 + 60)
        self.assertAlmostEqual(float(grade), expected, places=2)


class ProgressServiceTest(TestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(username="testuser", email="test@example.com", password="testpass123")
        self.course = Course.objects.create(title="Test Course", description="Test Description", is_published=True)
        self.module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        self.lesson1 = Lesson.objects.create(
            module=self.module, title="Lesson 1", order_number=1, duration_minutes=30, is_mandatory=True
        )
        self.lesson2 = Lesson.objects.create(
            module=self.module, title="Lesson 2", order_number=2, duration_minutes=30, is_mandatory=True
        )
        self.service = ProgressService()
        self.enrollment_service = EnrollmentService()
        self.enrollment = self.enrollment_service.enroll_user(self.user, self.course)

    def test_update_lesson_progress(self) -> None:
        progress = self.service.update_lesson_progress(
            enrollment=self.enrollment, lesson_id=self.lesson1.id, progress_percentage=50
        )
        self.assertEqual(progress.progress_percentage, 50)
        self.assertEqual(progress.status, LessonProgressStatus.IN_PROGRESS)
        self.assertIsNotNone(progress.started_at)

    def test_update_lesson_progress_to_completed(self) -> None:
        progress = self.service.update_lesson_progress(
            enrollment=self.enrollment, lesson_id=self.lesson1.id, progress_percentage=100
        )
        self.assertEqual(progress.progress_percentage, 100)
        self.assertEqual(progress.status, LessonProgressStatus.COMPLETED)
        self.assertIsNotNone(progress.completed_at)

    def test_get_enrollment_progress(self) -> None:
        self.service.update_lesson_progress(
            enrollment=self.enrollment, lesson_id=self.lesson1.id, progress_percentage=100
        )
        self.service.update_lesson_progress(
            enrollment=self.enrollment, lesson_id=self.lesson2.id, progress_percentage=50
        )
        progress = self.service.get_enrollment_progress(self.enrollment)
        self.assertEqual(progress["total"], 2)
        self.assertEqual(progress["completed"], 1)
        self.assertEqual(progress["in_progress"], 1)
        self.assertEqual(progress["not_started"], 0)

    def test_auto_complete_enrollment(self) -> None:
        self.service.update_lesson_progress(
            enrollment=self.enrollment, lesson_id=self.lesson1.id, progress_percentage=100
        )
        self.service.update_lesson_progress(
            enrollment=self.enrollment, lesson_id=self.lesson2.id, progress_percentage=100
        )
        enrollment = CourseEnrollment.objects.get(id=self.enrollment.id)
        self.assertEqual(enrollment.status, EnrollmentStatus.COMPLETED)
        self.assertIsNotNone(enrollment.final_grade)
