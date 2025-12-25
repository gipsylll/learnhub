from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from rest_framework.request import Request as DRFRequest

from apps.assignments.permissions import IsTeacherOrReadOnly

User = get_user_model()


class IsTeacherOrReadOnlyPermissionTests(TestCase):
    def setUp(self) -> None:
        self.factory = RequestFactory()
        self.permission = IsTeacherOrReadOnly()
        self.student = User.objects.create_user(
            username="student", email="student@test.com", password="password", is_staff=False
        )
        self.teacher = User.objects.create_user(
            username="teacher", email="teacher@test.com", password="password", is_staff=True
        )
        self.view = None

    def test_student_can_read(self) -> None:
        request = self.factory.get("/assignments/")
        drf_request = DRFRequest(request)
        drf_request.user = self.student
        has_permission = self.permission.has_permission(drf_request, self.view)
        self.assertTrue(has_permission)

    def test_teacher_can_read(self) -> None:
        request = self.factory.get("/assignments/")
        drf_request = DRFRequest(request)
        drf_request.user = self.teacher
        has_permission = self.permission.has_permission(drf_request, self.view)
        self.assertTrue(has_permission)

    def test_student_cannot_create(self) -> None:
        request = self.factory.post("/assignments/")
        drf_request = DRFRequest(request)
        drf_request.user = self.student
        has_permission = self.permission.has_permission(drf_request, self.view)
        self.assertFalse(has_permission)

    def test_teacher_can_create(self) -> None:
        request = self.factory.post("/assignments/")
        drf_request = DRFRequest(request)
        drf_request.user = self.teacher
        has_permission = self.permission.has_permission(drf_request, self.view)
        self.assertTrue(has_permission)

    def test_unauthenticated_can_read(self) -> None:
        from django.contrib.auth.models import AnonymousUser

        request = self.factory.get("/assignments/")
        drf_request = DRFRequest(request)
        drf_request.user = AnonymousUser()
        has_permission = self.permission.has_permission(drf_request, self.view)
        self.assertTrue(has_permission)

    def test_unauthenticated_cannot_create(self) -> None:
        from django.contrib.auth.models import AnonymousUser

        request = self.factory.post("/assignments/")
        drf_request = DRFRequest(request)
        drf_request.user = AnonymousUser()
        has_permission = self.permission.has_permission(drf_request, self.view)
        self.assertFalse(has_permission)

    def test_student_cannot_update(self) -> None:
        request = self.factory.patch("/assignments/1/")
        drf_request = DRFRequest(request)
        drf_request.user = self.student
        has_permission = self.permission.has_permission(drf_request, self.view)
        self.assertFalse(has_permission)

    def test_teacher_can_update(self) -> None:
        request = self.factory.patch("/assignments/1/")
        drf_request = DRFRequest(request)
        drf_request.user = self.teacher
        has_permission = self.permission.has_permission(drf_request, self.view)
        self.assertTrue(has_permission)
