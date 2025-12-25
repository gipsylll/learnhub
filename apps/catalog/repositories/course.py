from uuid import UUID

from django.db.models import QuerySet

from apps.accounts.models import User
from apps.catalog.models import Course


class CourseRepository:
    @staticmethod
    def get_by_id(course_id: UUID) -> Course | None:
        try:
            return Course.objects.get(id=course_id)
        except Course.DoesNotExist:
            return None

    @staticmethod
    def get_all() -> QuerySet[Course]:
        return Course.objects.all()

    @staticmethod
    def get_published() -> QuerySet[Course]:
        return Course.objects.filter(is_published=True)

    @staticmethod
    def filter_by_instructor(instructor: User) -> QuerySet[Course]:
        return Course.objects.filter(instructor=instructor)

    @staticmethod
    def filter_by_level(level: str) -> QuerySet[Course]:
        return Course.objects.filter(level=level)

    @staticmethod
    def filter_by_tags(tags: list[str]) -> QuerySet[Course]:
        return Course.objects.filter(tags__overlap=tags)

    @staticmethod
    def search(query: str) -> QuerySet[Course]:
        from django.db.models import Q

        return Course.objects.filter(Q(title__icontains=query) | Q(description__icontains=query))

    @staticmethod
    def create(
        title: str, description: str, level: str, tags: list[str], is_published: bool, instructor: User | None = None
    ) -> Course:
        return Course.objects.create(
            title=title,
            description=description,
            level=level,
            tags=tags,
            is_published=is_published,
            instructor=instructor,
        )

    @staticmethod
    def update(
        course: Course,
        title: str | None = None,
        description: str | None = None,
        level: str | None = None,
        tags: list[str] | None = None,
        is_published: bool | None = None,
    ) -> Course:
        if title is not None:
            course.title = title
        if description is not None:
            course.description = description
        if level is not None:
            course.level = level
        if tags is not None:
            course.tags = tags
        if is_published is not None:
            course.is_published = is_published
        course.save()
        return course

    @staticmethod
    def delete(course: Course) -> None:
        course.delete()

    @staticmethod
    def exists(course_id: UUID) -> bool:
        return Course.objects.filter(id=course_id).exists()

    @staticmethod
    def prefetch_modules_and_lessons(course_id: UUID) -> Course | None:
        try:
            return Course.objects.prefetch_related("modules__lessons", "prerequisites__required_course").get(
                id=course_id
            )
        except Course.DoesNotExist:
            return None
