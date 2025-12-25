from uuid import UUID

from django.core.exceptions import ValidationError as DjangoValidationError

from apps.catalog.models import Module
from apps.catalog.repositories import CourseRepository, ModuleRepository
from apps.catalog.schemas import ModuleCreateInput, ModuleUpdateInput


class ModuleService:
    def __init__(
        self, repository: ModuleRepository | None = None, course_repository: CourseRepository | None = None
    ) -> None:
        self.repository = repository or ModuleRepository()
        self.course_repository = course_repository or CourseRepository()

    def create_module(self, course_id: UUID, input_data: ModuleCreateInput) -> Module:
        course = self.course_repository.get_by_id(course_id)
        if course is None:
            raise ValueError("Курс не найден")
        module = self.repository.create(
            course=course,
            title=input_data.title,
            description=input_data.description,
            order_number=input_data.order_number,
            is_mandatory=input_data.is_mandatory,
        )
        try:
            module.full_clean()
            module.save()
        except DjangoValidationError as e:
            self.repository.delete(module)
            raise DjangoValidationError(f"Ошибка валидации модуля: {e}") from e
        return module

    def update_module(self, module_id: UUID, input_data: ModuleUpdateInput) -> Module:
        module = self.repository.get_by_id(module_id)
        if module is None:
            raise ValueError("Модуль не найден")
        updated_module = self.repository.update(
            module=module,
            title=input_data.title,
            description=input_data.description,
            order_number=input_data.order_number,
            is_mandatory=input_data.is_mandatory,
        )
        try:
            updated_module.full_clean()
            updated_module.save()
        except DjangoValidationError as e:
            raise DjangoValidationError(f"Ошибка валидации модуля: {e}") from e
        return updated_module

    def get_module(self, module_id: UUID) -> Module:
        module = self.repository.get_by_id(module_id)
        if module is None:
            raise ValueError("Модуль не найден")
        return module

    def get_module_with_lessons(self, module_id: UUID) -> Module:
        module = self.repository.prefetch_lessons(module_id)
        if module is None:
            raise ValueError("Модуль не найден")
        return module

    def get_modules_by_course(self, course_id: UUID) -> list[Module]:
        return list(self.repository.filter_by_course(course_id).prefetch_related("lessons"))
