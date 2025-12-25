from typing import Any
from uuid import UUID

from django.db.models import QuerySet

from apps.catalog.models import Lesson, Module


class LessonRepository:
    @staticmethod
    def get_by_id(lesson_id: UUID) -> Lesson | None:
        try:
            return Lesson.objects.get(id=lesson_id)
        except Lesson.DoesNotExist:
            return None

    @staticmethod
    def get_all() -> QuerySet[Lesson]:
        return Lesson.objects.all()

    @staticmethod
    def filter_by_module(module_id: UUID) -> QuerySet[Lesson]:
        return Lesson.objects.filter(module_id=module_id)

    @staticmethod
    def filter_by_course(course_id: UUID) -> QuerySet[Lesson]:
        return Lesson.objects.filter(module__course_id=course_id)

    @staticmethod
    def create(
        module: Module,
        title: str,
        content: str,
        video_url: str | None,
        duration_minutes: int,
        order_number: int,
        is_mandatory: bool,
    ) -> Lesson:
        lesson = Lesson.objects.create(
            module=module,
            title=title,
            content=content,
            video_url=video_url or "",
            duration_minutes=duration_minutes,
            order_number=order_number,
            is_mandatory=is_mandatory,
        )
        return lesson

    @staticmethod
    def update(
        lesson: Lesson,
        title: Any = ...,
        content: Any = ...,
        video_url: Any = ...,
        duration_minutes: Any = ...,
        order_number: Any = ...,
        is_mandatory: Any = ...,
    ) -> Lesson:
        if title is not ...:
            lesson.title = title
        if content is not ...:
            lesson.content = content
        if video_url is not ...:
            lesson.video_url = video_url
        if duration_minutes is not ...:
            lesson.duration_minutes = duration_minutes
        if order_number is not ...:
            lesson.order_number = order_number
        if is_mandatory is not ...:
            lesson.is_mandatory = is_mandatory
        lesson.save()
        return lesson

    @staticmethod
    def delete(lesson: Lesson) -> None:
        lesson.delete()

    @staticmethod
    def exists(lesson_id: UUID) -> bool:
        return Lesson.objects.filter(id=lesson_id).exists()
