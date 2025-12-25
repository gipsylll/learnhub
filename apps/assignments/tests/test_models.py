from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.assignments.models import Assignment
from apps.catalog.models import Lesson


@pytest.mark.django_db
def test_assignment_create(lesson: Lesson):
    assignment = Assignment(
        lesson=lesson, title="Test assignment", due_at=timezone.now() + timedelta(days=1), max_points=10
    )
    assignment.full_clean()
    assignment.save()
    assert assignment.pk is not None


@pytest.mark.django_db
def test_assignment_deadline_in_past_fails(lesson: Lesson):
    assignment = Assignment(
        lesson=lesson, title="Bad assignment", due_at=timezone.now() - timedelta(days=1), max_points=10
    )
    with pytest.raises(ValidationError):
        assignment.full_clean()


@pytest.mark.django_db
def test_assignment_soft_delete(assignment: Assignment):
    assignment.delete()
    assignment.refresh_from_db()
    assert assignment.is_deleted is True


@pytest.mark.django_db
def test_assignment_alive_manager_filters_deleted(assignment: Assignment):
    assignment.delete()
    alive_assignments = Assignment.objects.all()
    assert assignment not in alive_assignments
