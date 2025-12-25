from datetime import datetime
from uuid import uuid4

from django.test import TestCase
from pydantic import ValidationError

from apps.accounts.models import User, UserRole
from apps.catalog.models import Course, CourseLevel, Module
from apps.catalog.schemas import (
    CourseCreateInput,
    CourseDetailOutput,
    CourseListFilters,
    CourseListOutput,
    CourseUpdateInput,
    LessonCreateInput,
    ModuleCreateInput,
    ModuleDetailOutput,
    PaginationParams,
)


class CourseCreateInputTests(TestCase):
    def test_valid_course_create_input(self) -> None:
        schema = CourseCreateInput(
            title="Python для начинающих",
            description="Изучите основы Python",
            level=CourseLevel.BEGINNER,
            tags=["python", "programming"],
            is_published=False,
        )
        self.assertEqual(schema.title, "Python для начинающих")
        self.assertEqual(schema.level, CourseLevel.BEGINNER)
        self.assertEqual(schema.tags, ["python", "programming"])

    def test_title_stripped(self) -> None:
        schema = CourseCreateInput(title="  Python для начинающих  ")
        self.assertEqual(schema.title, "Python для начинающих")

    def test_empty_title_raises_error(self) -> None:
        with self.assertRaises(ValidationError):
            CourseCreateInput(title="")

    def test_title_too_long_raises_error(self) -> None:
        with self.assertRaises(ValidationError):
            CourseCreateInput(title="a" * 201)

    def test_tags_normalized(self) -> None:
        schema = CourseCreateInput(title="Test Course", tags=["python", "  python  ", "", "django", "django"])
        self.assertEqual(schema.tags, ["python", "django"])

    def test_tags_max_limit(self) -> None:
        with self.assertRaises(ValidationError):
            CourseCreateInput(title="Test Course", tags=[f"tag{i}" for i in range(15)])


class CourseUpdateInputTests(TestCase):
    def test_partial_update(self) -> None:
        schema = CourseUpdateInput(title="Updated Title", description=None, level=None, tags=None, is_published=None)
        self.assertEqual(schema.title, "Updated Title")
        self.assertIsNone(schema.description)

    def test_all_fields_none(self) -> None:
        schema = CourseUpdateInput(title=None, description=None, level=None, tags=None, is_published=None)
        self.assertIsNone(schema.title)
        self.assertIsNone(schema.description)


class CourseListOutputTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(
            title="Test Course", description="Test Description", instructor=self.instructor, level=CourseLevel.BEGINNER
        )

    def test_from_model(self) -> None:
        output = CourseListOutput.from_model(self.course)
        self.assertEqual(output.id, self.course.id)
        self.assertEqual(output.title, "Test Course")
        self.assertEqual(output.instructor_id, self.instructor.id)
        self.assertEqual(output.modules_count, 0)

    def test_from_attributes(self) -> None:
        output = CourseListOutput.model_validate(self.course)
        self.assertEqual(output.id, self.course.id)
        self.assertEqual(output.title, "Test Course")


class CourseDetailOutputTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(
            title="Test Course", description="Test Description", instructor=self.instructor, level=CourseLevel.BEGINNER
        )
        self.module = Module.objects.create(course=self.course, title="Test Module", order_number=1)

    def test_computed_fields(self) -> None:
        course_data = {
            "id": self.course.id,
            "title": self.course.title,
            "description": self.course.description,
            "instructor": None,
            "is_published": False,
            "level": CourseLevel.BEGINNER,
            "tags": [],
            "modules": [
                {
                    "id": self.module.id,
                    "course_id": self.course.id,
                    "title": self.module.title,
                    "description": self.module.description,
                    "order_number": self.module.order_number,
                    "is_mandatory": self.module.is_mandatory,
                    "lessons": [],
                    "created_at": datetime.now(),
                    "updated_at": datetime.now(),
                }
            ],
            "prerequisites": [],
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
        }
        output = CourseDetailOutput.model_validate(course_data)
        self.assertEqual(output.modules_count, 1)
        self.assertEqual(output.total_lessons_count, 0)


class ModuleCreateInputTests(TestCase):
    def test_valid_module_create_input(self) -> None:
        schema = ModuleCreateInput(
            title="Введение в Python", description="Основы синтаксиса", order_number=1, is_mandatory=True
        )
        self.assertEqual(schema.title, "Введение в Python")
        self.assertEqual(schema.order_number, 1)

    def test_order_number_must_be_positive(self) -> None:
        with self.assertRaises(ValidationError):
            ModuleCreateInput(title="Test", order_number=0)


class ModuleDetailOutputTests(TestCase):
    def test_computed_lessons_count(self) -> None:
        module_data = {
            "id": uuid4(),
            "course_id": uuid4(),
            "title": "Test Module",
            "description": "Test Description",
            "order_number": 1,
            "is_mandatory": True,
            "lessons": [
                {
                    "id": uuid4(),
                    "module_id": uuid4(),
                    "title": "Lesson 1",
                    "content": "Content",
                    "video_url": None,
                    "duration_minutes": 30,
                    "order_number": 1,
                    "is_mandatory": True,
                    "created_at": datetime.now(),
                    "updated_at": datetime.now(),
                }
            ],
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
        }
        output = ModuleDetailOutput.model_validate(module_data)
        self.assertEqual(output.lessons_count, 1)


class LessonCreateInputTests(TestCase):
    def test_valid_lesson_create_input(self) -> None:
        from pydantic import HttpUrl

        schema = LessonCreateInput(
            title="Переменные и типы данных",
            content="Изучите основы работы с переменными",
            video_url=HttpUrl("https://example.com/video.mp4"),
            duration_minutes=30,
            order_number=1,
            is_mandatory=True,
        )
        self.assertEqual(schema.title, "Переменные и типы данных")
        self.assertEqual(schema.duration_minutes, 30)

    def test_duration_must_be_non_negative(self) -> None:
        with self.assertRaises(ValidationError):
            LessonCreateInput(title="Test", order_number=1, duration_minutes=-1, video_url=None)


class CourseListFiltersTests(TestCase):
    def test_valid_filters(self) -> None:
        filters = CourseListFilters(
            published_only=True, instructor=None, level=CourseLevel.BEGINNER, tags=["python", "django"], search="Python"
        )
        self.assertTrue(filters.published_only)
        self.assertEqual(filters.level, CourseLevel.BEGINNER)
        self.assertEqual(filters.tags, ["python", "django"])

    def test_tags_from_string(self) -> None:
        filters = CourseListFilters.model_validate({"tags": "python,django,web"})
        self.assertEqual(filters.tags, ["python", "django", "web"])

    def test_search_stripped(self) -> None:
        filters = CourseListFilters.model_validate({"search": "  Python  "})
        self.assertEqual(filters.search, "Python")


class PaginationParamsTests(TestCase):
    def test_default_values(self) -> None:
        params = PaginationParams()
        self.assertEqual(params.limit, 20)
        self.assertEqual(params.offset, 0)

    def test_limit_constraints(self) -> None:
        with self.assertRaises(ValidationError):
            PaginationParams(limit=0)
        with self.assertRaises(ValidationError):
            PaginationParams(limit=101)

    def test_offset_constraints(self) -> None:
        with self.assertRaises(ValidationError):
            PaginationParams(offset=-1)
