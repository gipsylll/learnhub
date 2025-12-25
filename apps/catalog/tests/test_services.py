from django.core.exceptions import ValidationError as DjangoValidationError
from django.test import TestCase

from apps.accounts.models import User, UserRole
from apps.catalog.models import Course, CourseLevel, Lesson, Module
from apps.catalog.schemas import CourseCreateInput, CourseUpdateInput
from apps.catalog.services import CourseService


class CourseServiceTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(
            title="Test Course", description="Test Description", instructor=self.instructor, level=CourseLevel.BEGINNER
        )
        self.service = CourseService()

    def test_create_course(self) -> None:
        input_data = CourseCreateInput(
            title="New Course", description="New Description", level=CourseLevel.INTERMEDIATE, tags=["python", "django"]
        )
        course = self.service.create_course(input_data, self.instructor)
        self.assertEqual(course.title, "New Course")
        self.assertEqual(course.instructor, self.instructor)
        self.assertEqual(course.level, CourseLevel.INTERMEDIATE)
        self.assertEqual(course.tags, ["python", "django"])

    def test_create_course_without_instructor(self) -> None:
        input_data = CourseCreateInput(title="Admin Course", description="Admin Description")
        course = self.service.create_course(input_data, None)
        self.assertIsNone(course.instructor)

    def test_get_course(self) -> None:
        course = self.service.get_course(self.course.id)
        self.assertEqual(course.id, self.course.id)
        self.assertEqual(course.title, "Test Course")

    def test_get_course_not_found(self) -> None:
        from uuid import uuid4

        with self.assertRaises(ValueError):
            self.service.get_course(uuid4())

    def test_update_course(self) -> None:
        input_data = CourseUpdateInput(
            title="Updated Title",
            description="Updated Description",
            level=CourseLevel.ADVANCED,
            tags=None,
            is_published=None,
        )
        updated_course = self.service.update_course(self.course.id, input_data)
        self.assertEqual(updated_course.title, "Updated Title")
        self.assertEqual(updated_course.description, "Updated Description")
        self.assertEqual(updated_course.level, CourseLevel.ADVANCED)

    def test_update_course_partial(self) -> None:
        input_data = CourseUpdateInput(
            title="Only Title Updated", description=None, level=None, tags=None, is_published=None
        )
        updated_course = self.service.update_course(self.course.id, input_data)
        self.assertEqual(updated_course.title, "Only Title Updated")
        self.assertEqual(updated_course.description, "Test Description")

    def test_publish_course(self) -> None:
        module = Module.objects.create(course=self.course, title="Module 1", order_number=1)
        Lesson.objects.create(module=module, title="Lesson 1", order_number=1)
        published_course = self.service.publish_course(self.course.id)
        self.assertTrue(published_course.is_published)

    def test_publish_course_without_modules_fails(self) -> None:
        with self.assertRaises(DjangoValidationError):
            self.service.publish_course(self.course.id)

    def test_get_course_with_details(self) -> None:
        module = Module.objects.create(course=self.course, title="Module 1", order_number=1)
        Lesson.objects.create(module=module, title="Lesson 1", order_number=1)
        course = self.service.get_course_with_details(self.course.id)
        self.assertEqual(course.id, self.course.id)
        self.assertEqual(course.modules.count(), 1)
        first_module = course.modules.first()
        self.assertIsNotNone(first_module)
        if first_module is None:
            self.fail("Module should not be None")
        self.assertEqual(first_module.lessons.count(), 1)
