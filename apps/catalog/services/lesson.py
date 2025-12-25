from uuid import UUID

from django.core.exceptions import ValidationError as DjangoValidationError

from apps.catalog.models import Lesson
from apps.catalog.repositories import LessonRepository, ModuleRepository
from apps.catalog.schemas import LessonCreateInput, LessonUpdateInput


class LessonService:
    def __init__(
        self, repository: LessonRepository | None = None, module_repository: ModuleRepository | None = None
    ) -> None:
        self.repository = repository or LessonRepository()
        self.module_repository = module_repository or ModuleRepository()

    def create_lesson(self, module_id: UUID, input_data: LessonCreateInput) -> Lesson:
        module = self.module_repository.get_by_id(module_id)
        if module is None:
            raise ValueError("Модуль не найден")
        video_url_str = None
        if input_data.video_url:
            video_url_str = str(input_data.video_url)
        lesson = self.repository.create(
            module=module,
            title=input_data.title,
            content=input_data.content,
            video_url=video_url_str,
            duration_minutes=input_data.duration_minutes,
            order_number=input_data.order_number,
            is_mandatory=input_data.is_mandatory,
        )
        try:
            lesson.full_clean()
            lesson.save()
        except DjangoValidationError as e:
            self.repository.delete(lesson)
            raise DjangoValidationError(f"Ошибка валидации урока: {e}") from e
        return lesson

    def update_lesson(self, lesson_id: UUID, input_data: LessonUpdateInput) -> Lesson:
        lesson = self.repository.get_by_id(lesson_id)
        if lesson is None:
            raise ValueError("Урок не найден")
        update_kwargs = {}
        if "title" in input_data.model_fields_set:
            update_kwargs["title"] = input_data.title
        if "content" in input_data.model_fields_set:
            update_kwargs["content"] = input_data.content
        if "video_url" in input_data.model_fields_set:
            update_kwargs["video_url"] = str(input_data.video_url) if input_data.video_url is not None else None
        if "duration_minutes" in input_data.model_fields_set:
            update_kwargs["duration_minutes"] = input_data.duration_minutes
        if "order_number" in input_data.model_fields_set:
            update_kwargs["order_number"] = input_data.order_number
        if "is_mandatory" in input_data.model_fields_set:
            update_kwargs["is_mandatory"] = input_data.is_mandatory
        updated_lesson = self.repository.update(lesson=lesson, **update_kwargs)
        try:
            updated_lesson.full_clean()
            updated_lesson.save()
        except DjangoValidationError as e:
            raise DjangoValidationError(f"Ошибка валидации урока: {e}") from e
        return updated_lesson

    def get_lesson(self, lesson_id: UUID) -> Lesson:
        lesson = self.repository.get_by_id(lesson_id)
        if lesson is None:
            raise ValueError("Урок не найден")
        return lesson

    def get_lessons_by_module(self, module_id: UUID) -> list[Lesson]:
        return list(self.repository.filter_by_module(module_id))

    def get_lessons_by_course(self, course_id: UUID) -> list[Lesson]:
        return list(self.repository.filter_by_course(course_id).select_related("module__course"))
