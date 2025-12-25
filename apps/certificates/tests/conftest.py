from decimal import Decimal

import pytest
from django.utils import timezone

from apps.accounts.models import User, UserRole
from apps.catalog.models import Course, CourseLevel
from apps.certificates.models import Certificate
from apps.enrollments.models import CourseEnrollment, EnrollmentStatus


@pytest.fixture
def student_user(db):
    return User.objects.create_user(
        username="student", email="student@test.com", password="password", role=UserRole.STUDENT
    )


@pytest.fixture
def instructor_user(db):
    return User.objects.create_instructor(username="instructor", email="instructor@test.com", password="password")


@pytest.fixture
def course(db, instructor_user):
    return Course.objects.create(
        title="Test course",
        description="Course description",
        instructor=instructor_user,
        level=CourseLevel.BEGINNER,
    )


@pytest.fixture
def active_enrollment(db, student_user, course):
    return CourseEnrollment.objects.create(user=student_user, course=course, status=EnrollmentStatus.ACTIVE)


@pytest.fixture
def completed_enrollment(db, student_user, course):
    return CourseEnrollment.objects.create(
        user=student_user,
        course=course,
        status=EnrollmentStatus.COMPLETED,
        completed_at=timezone.now(),
        final_grade=Decimal("85.00"),
    )


@pytest.fixture
def certificate(db, completed_enrollment):
    return Certificate.objects.create(enrollment=completed_enrollment)
