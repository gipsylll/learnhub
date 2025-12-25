import pytest

from apps.accounts.models import User, UserRole
from apps.catalog.models import Course, CourseLevel, Lesson, Module


@pytest.fixture
def instructor() -> User:
    return User.objects.create_user(
        username="test_instructor", email="instructor@test.com", password="testpass123", role=UserRole.INSTRUCTOR
    )


@pytest.fixture
def student() -> User:
    return User.objects.create_user(
        username="test_student", email="student@test.com", password="testpass123", role=UserRole.STUDENT
    )


@pytest.fixture
def admin_user() -> User:
    return User.objects.create_user(
        username="test_admin", email="admin@test.com", password="testpass123", role=UserRole.ADMIN
    )


@pytest.fixture
def course(instructor: User) -> Course:
    return Course.objects.create(
        title="Test Course", description="Test Description", instructor=instructor, level=CourseLevel.BEGINNER
    )


@pytest.fixture
def module(course: Course) -> Module:
    return Module.objects.create(course=course, title="Test Module", order_number=1)


@pytest.fixture
def lesson(module: Module) -> Lesson:
    return Lesson.objects.create(module=module, title="Test Lesson", order_number=1, content="Test Content")


@pytest.fixture
def published_course(instructor: User, module: Module, lesson: Lesson) -> Course:
    course = Course.objects.create(
        title="Published Course",
        description="Published Description",
        instructor=instructor,
        level=CourseLevel.BEGINNER,
        is_published=True,
    )
    module.course = course
    module.save()
    return course
