from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apps.accounts.models import User, UserRole
from apps.catalog.models import Course, CourseLevel, Lesson, Module

UserModel: type["User"] = get_user_model()


class CourseAPITests(APITestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.instructor = UserModel.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.student = UserModel.objects.create_user(
            username="student", email="student@test.com", password="testpass123", role=UserRole.STUDENT
        )
        self.course = Course.objects.create(
            title="Test Course", description="Test Description", instructor=self.instructor, level=CourseLevel.BEGINNER
        )

    def test_list_courses(self) -> None:
        url = reverse("catalog:course-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["count"], 1)

    def test_course_detail(self) -> None:
        url = reverse("catalog:course-detail", kwargs={"course_id": str(self.course.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Test Course")

    def test_create_course_as_instructor(self) -> None:
        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:course-create")
        data = {
            "title": "New Course",
            "description": "New Description",
            "level": CourseLevel.INTERMEDIATE,
            "tags": ["python", "django"],
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "New Course")
        self.assertEqual(response.data["instructor"]["id"], str(self.instructor.id))

    def test_create_course_as_student_forbidden(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = reverse("catalog:course-create")
        data = {"title": "New Course", "description": "New Description"}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filter_courses_by_level(self) -> None:
        Course.objects.create(title="Advanced Course", instructor=self.instructor, level=CourseLevel.ADVANCED)
        url = reverse("catalog:course-list")
        response = self.client.get(url, {"level": CourseLevel.BEGINNER})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["level"], CourseLevel.BEGINNER.value)

    def test_publish_course(self) -> None:
        module = Module.objects.create(course=self.course, title="Module 1", order_number=1)
        Lesson.objects.create(module=module, title="Lesson 1", order_number=1)
        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:course-publish", kwargs={"course_id": str(self.course.id)})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.course.refresh_from_db()
        self.assertTrue(self.course.is_published)

    def test_publish_course_without_modules_fails(self) -> None:
        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:course-publish", kwargs={"course_id": str(self.course.id)})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_course_with_tests_view(self) -> None:
        module = Module.objects.create(course=self.course, title="Module 1", order_number=1)
        Lesson.objects.create(module=module, title="Lesson 1", order_number=1, duration_minutes=30)
        url = reverse("catalog:course-with-tests", kwargs={"course_id": str(self.course.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(self.course.id))
        self.assertIn("modules", response.data)
        self.assertIn("assignments", response.data)

    def test_course_with_tests_view_nonexistent(self) -> None:
        from uuid import uuid4

        url = reverse("catalog:course-with-tests", kwargs={"course_id": str(uuid4())})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_course_tests_view(self) -> None:
        url = reverse("catalog:course-tests", kwargs={"course_id": str(self.course.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["course_id"], str(self.course.id))
        self.assertIn("assignments", response.data)
        self.assertIn("tests", response.data)

    def test_course_tests_view_nonexistent(self) -> None:
        from uuid import uuid4

        url = reverse("catalog:course-tests", kwargs={"course_id": str(uuid4())})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_course_as_instructor(self) -> None:
        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:course-update", kwargs={"course_id": str(self.course.id)})
        data = {"title": "Updated Course", "description": "Updated Description"}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Updated Course")
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, "Updated Course")

    def test_update_course_as_student_forbidden(self) -> None:
        self.client.force_authenticate(user=self.student)
        url = reverse("catalog:course-update", kwargs={"course_id": str(self.course.id)})
        data = {"title": "Hacked Course"}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_course_nonexistent(self) -> None:
        from uuid import uuid4

        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:course-update", kwargs={"course_id": str(uuid4())})
        data = {"title": "Nonexistent"}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ModuleAPITests(APITestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.instructor = UserModel.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(title="Test Course", instructor=self.instructor)
        self.module = Module.objects.create(course=self.course, title="Test Module", order_number=1)

    def test_list_modules(self) -> None:
        url = reverse("catalog:module-list", kwargs={"course_id": str(self.course.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["count"], 1)

    def test_create_module_as_instructor(self) -> None:
        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:module-create", kwargs={"course_id": str(self.course.id)})
        data = {"title": "New Module", "description": "New Description", "order_number": 2, "is_mandatory": True}
        response = self.client.post(url, data, format="json")
        if response.status_code != status.HTTP_201_CREATED:
            print(f"Error response: {response.data}")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "New Module")

    def test_list_all_modules(self) -> None:
        url = reverse("catalog:module-list-all")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)
        self.assertIsInstance(response.data["results"], list)

    def test_list_all_modules_filtered_by_course(self) -> None:
        url = reverse("catalog:module-list-all")
        response = self.client.get(url, {"course": str(self.course.id)})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIsInstance(response.data["results"], list)
        for module in response.data["results"]:
            self.assertEqual(module["course_id"], str(self.course.id))

    def test_module_detail(self) -> None:
        url = reverse("catalog:module-detail", kwargs={"module_id": str(self.module.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(self.module.id))
        self.assertEqual(response.data["title"], "Test Module")

    def test_update_module_as_instructor(self) -> None:
        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:module-update", kwargs={"module_id": str(self.module.id)})
        data = {"title": "Updated Module", "description": "Updated Description"}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Updated Module")
        self.module.refresh_from_db()
        self.assertEqual(self.module.title, "Updated Module")

    def test_update_module_as_student_forbidden(self) -> None:
        student = UserModel.objects.create_user(
            username="student2", email="student2@test.com", password="testpass123", role=UserRole.STUDENT
        )
        self.client.force_authenticate(user=student)
        url = reverse("catalog:module-update", kwargs={"module_id": str(self.module.id)})
        data = {"title": "Hacked Module"}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_module_nonexistent(self) -> None:
        from uuid import uuid4

        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:module-update", kwargs={"module_id": str(uuid4())})
        data = {"title": "Nonexistent"}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_module_list_pagination(self) -> None:
        for i in range(5):
            Module.objects.create(course=self.course, title=f"Module {i}", order_number=i + 2)
        url = reverse("catalog:module-list", kwargs={"course_id": str(self.course.id)})
        response = self.client.get(url, {"limit": 2, "offset": 0})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)
        self.assertEqual(response.data["count"], 6)
        self.assertIsNotNone(response.data["next"])

    def test_module_detail_nonexistent(self) -> None:
        from uuid import uuid4

        url = reverse("catalog:module-detail", kwargs={"module_id": str(uuid4())})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LessonAPITests(APITestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.instructor = UserModel.objects.create_user(
            username="instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
        )
        self.course = Course.objects.create(title="Test Course", instructor=self.instructor)
        self.module = Module.objects.create(course=self.course, title="Test Module", order_number=1)
        self.lesson = Lesson.objects.create(module=self.module, title="Test Lesson", order_number=1)

    def test_list_lessons(self) -> None:
        url = reverse("catalog:lesson-list", kwargs={"module_id": str(self.module.id)})
        response = self.client.get(url)
        if response.status_code != status.HTTP_200_OK:
            print(f"Error response: {response.data}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["count"], 1)

    def test_create_lesson_as_instructor(self) -> None:
        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:lesson-create", kwargs={"module_id": str(self.module.id)})
        data = {"title": "New Lesson", "content": "New Content", "order_number": 2, "is_mandatory": True}
        response = self.client.post(url, data, format="json")
        if response.status_code != status.HTTP_201_CREATED:
            print(f"Error response: {response.data}")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "New Lesson")

    def test_list_all_lessons(self) -> None:
        url = reverse("catalog:lesson-list-all")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)
        self.assertIsInstance(response.data["results"], list)

    def test_list_all_lessons_filtered_by_module(self) -> None:
        url = reverse("catalog:lesson-list-all")
        response = self.client.get(url, {"module": str(self.module.id)})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIsInstance(response.data["results"], list)
        for lesson in response.data["results"]:
            self.assertEqual(lesson["module_id"], str(self.module.id))

    def test_list_all_lessons_filtered_by_course(self) -> None:
        url = reverse("catalog:lesson-list-all")
        response = self.client.get(url, {"course": str(self.course.id)})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIsInstance(response.data["results"], list)

    def test_lesson_detail(self) -> None:
        url = reverse("catalog:lesson-detail", kwargs={"lesson_id": str(self.lesson.id)})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(self.lesson.id))
        self.assertEqual(response.data["title"], "Test Lesson")

    def test_update_lesson_as_instructor(self) -> None:
        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:lesson-update", kwargs={"lesson_id": str(self.lesson.id)})
        data = {"title": "Updated Lesson", "content": "Updated Content"}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Updated Lesson")
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.title, "Updated Lesson")

    def test_update_lesson_as_student_forbidden(self) -> None:
        student = UserModel.objects.create_user(
            username="student2", email="student2@test.com", password="testpass123", role=UserRole.STUDENT
        )
        self.client.force_authenticate(user=student)
        url = reverse("catalog:lesson-update", kwargs={"lesson_id": str(self.lesson.id)})
        data = {"title": "Hacked Lesson"}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_lesson_nonexistent(self) -> None:
        from uuid import uuid4

        self.client.force_authenticate(user=self.instructor)
        url = reverse("catalog:lesson-update", kwargs={"lesson_id": str(uuid4())})
        data = {"title": "Nonexistent"}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_lesson_list_pagination(self) -> None:
        for i in range(5):
            Lesson.objects.create(module=self.module, title=f"Lesson {i}", order_number=i + 2, duration_minutes=30)
        url = reverse("catalog:lesson-list", kwargs={"module_id": str(self.module.id)})
        response = self.client.get(url, {"limit": 2, "offset": 0})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)
        self.assertEqual(response.data["count"], 6)
        self.assertIsNotNone(response.data["next"])

    def test_lesson_list_pagination_max_limit(self) -> None:
        url = reverse("catalog:lesson-list", kwargs={"module_id": str(self.module.id)})
        response = self.client.get(url, {"limit": 200})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertLessEqual(len(response.data["results"]), 100)

    def test_lesson_detail_nonexistent(self) -> None:
        from uuid import uuid4

        url = reverse("catalog:lesson-detail", kwargs={"lesson_id": str(uuid4())})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
