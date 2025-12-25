from datetime import timedelta

import pytest
from django.utils import timezone

from apps.accounts.models import User
from apps.assignments.models import Assignment
from apps.catalog.models import Course, Lesson, Module


@pytest.fixture
def student_user(db):
    return User.objects.create_user(username="student", email="student@test.com", password="password", is_staff=False)


@pytest.fixture
def teacher_user(db):
    return User.objects.create_user(username="teacher", email="teacher@test.com", password="password", is_staff=True)


@pytest.fixture
def course(db):
    return Course.objects.create(title="Test course", description="Course description")


@pytest.fixture
def module(db, course):
    return Module.objects.create(
        title="Test module", description="Module description", order_number=1, is_mandatory=True, course=course
    )


@pytest.fixture
def lesson(db, module):
    return Lesson.objects.create(
        title="Test lesson",
        content="Lesson content",
        video_url="https://example.com/video",
        duration_minutes=10,
        order_number=1,
        is_mandatory=True,
        module=module,
    )


@pytest.fixture
def assignment(db, lesson):
    return Assignment.objects.create(
        lesson=lesson,
        title="Test assignment",
        due_at=timezone.now() + timedelta(days=1),
        max_points=10,
        is_required=True,
    )
