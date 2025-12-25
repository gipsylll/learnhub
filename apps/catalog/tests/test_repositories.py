from django.test import TestCase

from apps.accounts.models import User, UserRole
from apps.catalog.models import Course, CourseLevel, Lesson, Module
from apps.catalog.repositories import CourseRepository, LessonRepository, ModuleRepository


class CourseRepositoryTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course1 = Course.objects.create(
            title="Published Course",
            description="Description",
            instructor=self.instructor,
            level=CourseLevel.BEGINNER,
            is_published=True,
        )
        self.course2 = Course.objects.create(
            title="Unpublished Course",
            description="Description",
            instructor=self.instructor,
            level=CourseLevel.INTERMEDIATE,
            is_published=False,
        )
        self.repository = CourseRepository()

    def test_get_all(self) -> None:
        courses = list(self.repository.get_all())
        self.assertEqual(len(courses), 2)

    def test_get_published(self) -> None:
        courses = list(self.repository.get_published())
        self.assertEqual(len(courses), 1)
        self.assertEqual(courses[0].id, self.course1.id)

    def test_get_by_id(self) -> None:
        course = self.repository.get_by_id(self.course1.id)
        self.assertIsNotNone(course)
        self.assertEqual(course.id, self.course1.id)

    def test_get_by_id_not_found(self) -> None:
        from uuid import uuid4

        course = self.repository.get_by_id(uuid4())
        self.assertIsNone(course)

    def test_filter_by_level(self) -> None:
        courses = list(self.repository.get_all().filter(level=CourseLevel.BEGINNER))
        self.assertEqual(len(courses), 1)
        self.assertEqual(courses[0].level, CourseLevel.BEGINNER)

    def test_filter_by_instructor(self) -> None:
        courses = list(self.repository.get_all().filter(instructor=self.instructor))
        self.assertEqual(len(courses), 2)


class ModuleRepositoryTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(title="Test Course", instructor=self.instructor)
        self.module1 = Module.objects.create(course=self.course, title="Module 1", order_number=1)
        self.module2 = Module.objects.create(course=self.course, title="Module 2", order_number=2)
        self.repository = ModuleRepository()

    def test_get_by_course(self) -> None:
        modules = list(self.repository.filter_by_course(self.course.id))
        self.assertEqual(len(modules), 2)

    def test_get_by_id(self) -> None:
        module = self.repository.get_by_id(self.module1.id)
        self.assertIsNotNone(module)
        self.assertEqual(module.id, self.module1.id)


class LessonRepositoryTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(title="Test Course", instructor=self.instructor)
        self.module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        self.lesson1 = Lesson.objects.create(module=self.module, title="Lesson 1", order_number=1)
        self.lesson2 = Lesson.objects.create(module=self.module, title="Lesson 2", order_number=2)
        self.repository = LessonRepository()

    def test_get_by_module(self) -> None:
        lessons = list(self.repository.filter_by_module(self.module.id))
        self.assertEqual(len(lessons), 2)

    def test_get_by_id(self) -> None:
        lesson = self.repository.get_by_id(self.lesson1.id)
        self.assertIsNotNone(lesson)
        self.assertEqual(lesson.id, self.lesson1.id)
