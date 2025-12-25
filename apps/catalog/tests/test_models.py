from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from apps.accounts.models import User, UserRole
from apps.catalog.models import Course, CourseLevel, CoursePrerequisite, Lesson, Module


class CourseModelTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )

    def test_course_creation(self) -> None:
        course = Course.objects.create(
            title="Test Course", description="Test Description", instructor=self.instructor, level=CourseLevel.BEGINNER
        )
        self.assertEqual(course.title, "Test Course")
        self.assertEqual(course.instructor, self.instructor)
        self.assertFalse(course.is_published)

    def test_course_str(self) -> None:
        course = Course.objects.create(title="Test Course", instructor=self.instructor)
        self.assertEqual(str(course), "Test Course")

    def test_course_tags(self) -> None:
        course = Course.objects.create(title="Test Course", instructor=self.instructor, tags=["python", "django"])
        self.assertEqual(course.tags, ["python", "django"])


class ModuleModelTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(title="Test Course", instructor=self.instructor)

    def test_module_creation(self) -> None:
        module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        self.assertEqual(module.title, "Test Module")
        self.assertEqual(module.course, self.course)
        self.assertTrue(module.is_mandatory)

    def test_module_order_number_unique_per_course(self) -> None:
        Module.objects.create(course=self.course, title="Module 1", order_number=1)
        with self.assertRaises(IntegrityError):
            Module.objects.create(course=self.course, title="Module 2", order_number=1)

    def test_module_order_number_can_repeat_in_different_courses(self) -> None:
        course2 = Course.objects.create(title="Course 2", instructor=self.instructor)
        Module.objects.create(course=self.course, title="Module 1", order_number=1)
        module2 = Module.objects.create(course=course2, title="Module 1", order_number=1)
        self.assertEqual(module2.order_number, 1)


class LessonModelTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(title="Test Course", instructor=self.instructor)
        self.module = Module.objects.create(course=self.course, title="Test Module", order_number=1)

    def test_lesson_creation(self) -> None:
        lesson = Lesson.objects.create(module=self.module, title="Test Lesson", order_number=1, content="Test content")
        self.assertEqual(lesson.title, "Test Lesson")
        self.assertEqual(lesson.module, self.module)
        self.assertTrue(lesson.is_mandatory)

    def test_lesson_order_number_unique_per_module(self) -> None:
        Lesson.objects.create(module=self.module, title="Lesson 1", order_number=1)
        with self.assertRaises(IntegrityError):
            Lesson.objects.create(module=self.module, title="Lesson 2", order_number=1)


class CoursePrerequisiteTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course1 = Course.objects.create(title="Course 1", instructor=self.instructor)
        self.course2 = Course.objects.create(title="Course 2", instructor=self.instructor)

    def test_prerequisite_creation(self) -> None:
        prereq = CoursePrerequisite.objects.create(course=self.course1, required_course=self.course2)
        self.assertEqual(prereq.course, self.course1)
        self.assertEqual(prereq.required_course, self.course2)

    def test_prerequisite_cannot_require_itself(self) -> None:
        with self.assertRaises(ValidationError):
            prereq = CoursePrerequisite(course=self.course1, required_course=self.course1)
            prereq.full_clean()

    def test_circular_dependency_direct(self) -> None:
        from apps.catalog.services.prerequisites import check_circular_dependencies

        CoursePrerequisite.objects.create(course=self.course2, required_course=self.course1)
        with self.assertRaises(ValidationError):
            check_circular_dependencies(self.course1, self.course2)

    def test_circular_dependency_indirect(self) -> None:
        from apps.catalog.services.prerequisites import check_circular_dependencies

        course3 = Course.objects.create(title="Course 3", instructor=self.instructor)
        CoursePrerequisite.objects.create(course=self.course2, required_course=self.course1)
        CoursePrerequisite.objects.create(course=course3, required_course=self.course2)
        with self.assertRaises(ValidationError):
            check_circular_dependencies(self.course1, course3)
