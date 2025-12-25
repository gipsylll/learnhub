from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.assignments.models import Assignment


@pytest.mark.django_db
def test_student_cannot_create_assignment(student_user, lesson):
    client = APIClient()
    client.force_authenticate(user=student_user)
    url = reverse("assignments:assignment-list")
    response = client.post(
        url,
        {"lesson": lesson.id, "title": "Hack attempt", "due_at": "2030-01-01T12:00:00Z", "max_points": 10},
        format="json",
    )
    assert response.status_code == 403


@pytest.mark.django_db
def test_teacher_can_create_assignment(teacher_user, lesson):
    client = APIClient()
    client.force_authenticate(user=teacher_user)
    url = reverse("assignments:assignment-list")
    response = client.post(
        url,
        {"lesson": lesson.id, "title": "Normal assignment", "due_at": "2030-01-01T12:00:00Z", "max_points": 10},
        format="json",
    )
    assert response.status_code == 201
    assert response.data["title"] == "Normal assignment"
    assert response.data["max_points"] == 10


@pytest.mark.django_db
def test_teacher_can_update_assignment(teacher_user, assignment):
    client = APIClient()
    client.force_authenticate(user=teacher_user)
    url = reverse("assignments:assignment-detail", kwargs={"pk": assignment.id})
    response = client.patch(url, {"title": "Updated assignment", "max_points": 20}, format="json")
    assert response.status_code == 200
    assert response.data["title"] == "Updated assignment"
    assert response.data["max_points"] == 20
    assignment.refresh_from_db()
    assert assignment.title == "Updated assignment"
    assert assignment.max_points == 20


@pytest.mark.django_db
def test_student_cannot_update_assignment(student_user, assignment):
    client = APIClient()
    client.force_authenticate(user=student_user)
    url = reverse("assignments:assignment-detail", kwargs={"pk": assignment.id})
    response = client.patch(url, {"title": "Hacked assignment"}, format="json")
    assert response.status_code == 403


@pytest.mark.django_db
def test_teacher_can_delete_assignment(teacher_user, assignment):
    client = APIClient()
    client.force_authenticate(user=teacher_user)
    url = reverse("assignments:assignment-detail", kwargs={"pk": assignment.id})
    assignment_id = assignment.id
    response = client.delete(url)
    assert response.status_code == 204
    assert not Assignment.objects.filter(id=assignment_id).exists()


@pytest.mark.django_db
def test_student_cannot_delete_assignment(student_user, assignment):
    client = APIClient()
    client.force_authenticate(user=student_user)
    url = reverse("assignments:assignment-detail", kwargs={"pk": assignment.id})
    response = client.delete(url)
    assert response.status_code == 403


@pytest.mark.django_db
def test_list_assignments(student_user, assignment):
    client = APIClient()
    client.force_authenticate(user=student_user)
    url = reverse("assignments:assignment-list")
    response = client.get(url)
    assert response.status_code == 200
    assert len(response.data) >= 1
    assert any(a["id"] == str(assignment.id) for a in response.data)


@pytest.mark.django_db
def test_retrieve_assignment(student_user, assignment):
    client = APIClient()
    client.force_authenticate(user=student_user)
    url = reverse("assignments:assignment-detail", kwargs={"pk": assignment.id})
    response = client.get(url)
    assert response.status_code == 200
    assert response.data["id"] == str(assignment.id)
    assert response.data["title"] == assignment.title


@pytest.mark.django_db
def test_filter_assignments_by_is_required(teacher_user, lesson):
    client = APIClient()
    client.force_authenticate(user=teacher_user)
    required = Assignment.objects.create(
        lesson=lesson, title="Required", is_required=True, due_at=timezone.now() + timedelta(days=1), max_points=10
    )
    optional = Assignment.objects.create(
        lesson=lesson, title="Optional", is_required=False, due_at=timezone.now() + timedelta(days=1), max_points=10
    )
    url = reverse("assignments:assignment-list")
    response = client.get(url, {"is_required": "true"})
    assert response.status_code == 200
    assignment_ids = [a["id"] for a in response.data]
    assert str(required.id) in assignment_ids
    assert str(optional.id) not in assignment_ids
    assert all(a["is_required"] for a in response.data), (
        f"Expected all to be True, got: {[a['is_required'] for a in response.data]}"
    )


@pytest.mark.django_db
def test_filter_assignments_by_due_at_range(teacher_user, lesson):
    client = APIClient()
    client.force_authenticate(user=teacher_user)
    future_date = timezone.now() + timedelta(days=10)
    past_date = timezone.now() - timedelta(days=5)
    Assignment.objects.create(lesson=lesson, title="Future", due_at=future_date, max_points=10, is_required=True)
    Assignment.objects.create(lesson=lesson, title="Past", due_at=past_date, max_points=10, is_required=True)
    url = reverse("assignments:assignment-list")
    start_date = (timezone.now() + timedelta(days=1)).date().isoformat()
    end_date = (timezone.now() + timedelta(days=20)).date().isoformat()
    response = client.get(url, {"due_at_after": start_date, "due_at_before": end_date})
    assert response.status_code == 200
    assert len(response.data) >= 1


@pytest.mark.django_db
def test_unauthenticated_user_can_read_assignments(lesson):
    client = APIClient()
    Assignment.objects.create(
        lesson=lesson, title="Public", due_at=timezone.now() + timedelta(days=1), max_points=10, is_required=True
    )
    url = reverse("assignments:assignment-list")
    response = client.get(url)
    assert response.status_code == 200


@pytest.mark.django_db
def test_unauthenticated_user_cannot_create_assignment(lesson):
    client = APIClient()
    url = reverse("assignments:assignment-list")
    response = client.post(
        url,
        {"lesson": lesson.id, "title": "Hack attempt", "due_at": "2030-01-01T12:00:00Z", "max_points": 10},
        format="json",
    )
    assert response.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)
