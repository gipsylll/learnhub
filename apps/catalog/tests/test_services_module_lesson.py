from uuid import uuid4

from django.test import TestCase

from apps.accounts.models import User, UserRole
from apps.catalog.models import Course, CourseLevel, Lesson, Module
from apps.catalog.schemas import LessonCreateInput, LessonUpdateInput, ModuleCreateInput, ModuleUpdateInput
from apps.catalog.services import LessonService, ModuleService


class ModuleServiceTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(
            title="Test Course", description="Test Description", instructor=self.instructor, level=CourseLevel.BEGINNER
        )
        self.service = ModuleService()

    def test_create_module(self) -> None:
        input_data = ModuleCreateInput(
            title="New Module", description="New Description", order_number=1, is_mandatory=True
        )
        module = self.service.create_module(self.course.id, input_data)
        self.assertEqual(module.title, "New Module")
        self.assertEqual(module.course, self.course)
        self.assertEqual(module.order_number, 1)
        self.assertTrue(module.is_mandatory)

    def test_create_module_course_not_found(self) -> None:
        input_data = ModuleCreateInput(title="New Module", description="New Description", order_number=1)
        with self.assertRaises(ValueError):
            self.service.create_module(uuid4(), input_data)

    def test_get_module(self) -> None:
        module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        retrieved_module = self.service.get_module(module.id)
        self.assertEqual(retrieved_module.id, module.id)
        self.assertEqual(retrieved_module.title, "Test Module")

    def test_get_module_not_found(self) -> None:
        with self.assertRaises(ValueError):
            self.service.get_module(uuid4())

    def test_get_module_with_lessons(self) -> None:
        module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        Lesson.objects.create(module=module, title="Lesson 1", order_number=1, duration_minutes=30)
        retrieved_module = self.service.get_module_with_lessons(module.id)
        self.assertEqual(retrieved_module.id, module.id)
        self.assertEqual(retrieved_module.lessons.count(), 1)

    def test_get_module_with_lessons_not_found(self) -> None:
        with self.assertRaises(ValueError):
            self.service.get_module_with_lessons(uuid4())

    def test_update_module(self) -> None:
        module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        input_data = ModuleUpdateInput(
            title="Updated Module", description="Updated Description", order_number=2, is_mandatory=False
        )
        updated_module = self.service.update_module(module.id, input_data)
        self.assertEqual(updated_module.title, "Updated Module")
        self.assertEqual(updated_module.order_number, 2)
        self.assertFalse(updated_module.is_mandatory)

    def test_update_module_partial(self) -> None:
        module = Module.objects.create(course=self.course, title="Test Module", order_number=1, description="Original")
        input_data = ModuleUpdateInput(title="Only Title Updated")
        updated_module = self.service.update_module(module.id, input_data)
        self.assertEqual(updated_module.title, "Only Title Updated")
        self.assertEqual(updated_module.description, "Original")

    def test_update_module_not_found(self) -> None:
        input_data = ModuleUpdateInput(title="Updated")
        with self.assertRaises(ValueError):
            self.service.update_module(uuid4(), input_data)

    def test_get_modules_by_course(self) -> None:
        module1 = Module.objects.create(course=self.course, title="Module 1", order_number=1)
        module2 = Module.objects.create(course=self.course, title="Module 2", order_number=2)
        other_course = Course.objects.create(title="Other Course", description="Other")
        Module.objects.create(course=other_course, title="Other Module", order_number=1)
        modules = self.service.get_modules_by_course(self.course.id)
        self.assertEqual(len(modules), 2)
        module_ids = {m.id for m in modules}
        self.assertIn(module1.id, module_ids)
        self.assertIn(module2.id, module_ids)


class LessonServiceTests(TestCase):
    def setUp(self) -> None:
        self.instructor = User.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(
            title="Test Course", description="Test Description", instructor=self.instructor, level=CourseLevel.BEGINNER
        )
        self.module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        self.service = LessonService()

    def test_create_lesson(self) -> None:
        input_data = LessonCreateInput(
            title="New Lesson", content="New Content", duration_minutes=30, order_number=1, is_mandatory=True
        )
        lesson = self.service.create_lesson(self.module.id, input_data)
        self.assertEqual(lesson.title, "New Lesson")
        self.assertEqual(lesson.module, self.module)
        self.assertEqual(lesson.duration_minutes, 30)
        self.assertTrue(lesson.is_mandatory)

    def test_create_lesson_with_video_url(self) -> None:
        from pydantic import HttpUrl

        input_data = LessonCreateInput(
            title="New Lesson",
            content="New Content",
            video_url=HttpUrl("https://example.com/video"),
            duration_minutes=30,
            order_number=1,
        )
        lesson = self.service.create_lesson(self.module.id, input_data)
        self.assertEqual(lesson.video_url, "https://example.com/video")

    def test_create_lesson_module_not_found(self) -> None:
        input_data = LessonCreateInput(title="New Lesson", content="New Content", order_number=1)
        with self.assertRaises(ValueError):
            self.service.create_lesson(uuid4(), input_data)

    def test_get_lesson(self) -> None:
        lesson = Lesson.objects.create(module=self.module, title="Test Lesson", order_number=1, duration_minutes=30)
        retrieved_lesson = self.service.get_lesson(lesson.id)
        self.assertEqual(retrieved_lesson.id, lesson.id)
        self.assertEqual(retrieved_lesson.title, "Test Lesson")

    def test_get_lesson_not_found(self) -> None:
        with self.assertRaises(ValueError):
            self.service.get_lesson(uuid4())

    def test_update_lesson(self) -> None:
        lesson = Lesson.objects.create(module=self.module, title="Test Lesson", order_number=1, duration_minutes=30)
        input_data = LessonUpdateInput(
            title="Updated Lesson", content="Updated Content", duration_minutes=45, order_number=2, is_mandatory=False
        )
        updated_lesson = self.service.update_lesson(lesson.id, input_data)
        self.assertEqual(updated_lesson.title, "Updated Lesson")
        self.assertEqual(updated_lesson.duration_minutes, 45)
        self.assertEqual(updated_lesson.order_number, 2)
        self.assertFalse(updated_lesson.is_mandatory)

    def test_update_lesson_partial(self) -> None:
        lesson = Lesson.objects.create(
            module=self.module, title="Test Lesson", order_number=1, duration_minutes=30, content="Original"
        )
        input_data = LessonUpdateInput(title="Only Title Updated")
        updated_lesson = self.service.update_lesson(lesson.id, input_data)
        self.assertEqual(updated_lesson.title, "Only Title Updated")
        self.assertEqual(updated_lesson.content, "Original")

    def test_update_lesson_clear_video_url(self) -> None:
        lesson = Lesson.objects.create(
            module=self.module,
            title="Test Lesson",
            order_number=1,
            duration_minutes=30,
            video_url="https://example.com/video",
        )
        input_data = LessonUpdateInput(video_url=None)
        updated_lesson = self.service.update_lesson(lesson.id, input_data)
        self.assertIsNone(updated_lesson.video_url)

    def test_update_lesson_not_found(self) -> None:
        input_data = LessonUpdateInput(title="Updated")
        with self.assertRaises(ValueError):
            self.service.update_lesson(uuid4(), input_data)

    def test_get_lessons_by_module(self) -> None:
        lesson1 = Lesson.objects.create(module=self.module, title="Lesson 1", order_number=1, duration_minutes=30)
        lesson2 = Lesson.objects.create(module=self.module, title="Lesson 2", order_number=2, duration_minutes=30)
        other_module = Module.objects.create(course=self.course, title="Other Module", order_number=2)
        Lesson.objects.create(module=other_module, title="Other Lesson", order_number=1, duration_minutes=30)
        lessons = self.service.get_lessons_by_module(self.module.id)
        self.assertEqual(len(lessons), 2)
        lesson_ids = {l.id for l in lessons}
        self.assertIn(lesson1.id, lesson_ids)
        self.assertIn(lesson2.id, lesson_ids)

    def test_get_lessons_by_course(self) -> None:
        lesson1 = Lesson.objects.create(module=self.module, title="Lesson 1", order_number=1, duration_minutes=30)
        other_module = Module.objects.create(course=self.course, title="Other Module", order_number=2)
        lesson2 = Lesson.objects.create(module=other_module, title="Lesson 2", order_number=1, duration_minutes=30)
        other_course = Course.objects.create(title="Other Course", description="Other")
        other_course_module = Module.objects.create(course=other_course, title="Module", order_number=1)
        Lesson.objects.create(
            module=other_course_module, title="Other Course Lesson", order_number=1, duration_minutes=30
        )
        lessons = self.service.get_lessons_by_course(self.course.id)
        self.assertEqual(len(lessons), 2)
        lesson_ids = {l.id for l in lessons}
        self.assertIn(lesson1.id, lesson_ids)
        self.assertIn(lesson2.id, lesson_ids)
