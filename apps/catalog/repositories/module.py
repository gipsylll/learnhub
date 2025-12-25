from uuid import UUID

from django.db.models import QuerySet

from apps.catalog.models import Course, Module


class ModuleRepository:
    @staticmethod
    def get_by_id(module_id: UUID) -> Module | None:
        try:
            return Module.objects.get(id=module_id)
        except Module.DoesNotExist:
            return None

    @staticmethod
    def get_all() -> QuerySet[Module]:
        return Module.objects.all()

    @staticmethod
    def filter_by_course(course_id: UUID) -> QuerySet[Module]:
        return Module.objects.filter(course_id=course_id)

    @staticmethod
    def create(course: Course, title: str, description: str, order_number: int, is_mandatory: bool) -> Module:
        return Module.objects.create(
            course=course, title=title, description=description, order_number=order_number, is_mandatory=is_mandatory
        )

    @staticmethod
    def update(
        module: Module,
        title: str | None = None,
        description: str | None = None,
        order_number: int | None = None,
        is_mandatory: bool | None = None,
    ) -> Module:
        if title is not None:
            module.title = title
        if description is not None:
            module.description = description
        if order_number is not None:
            module.order_number = order_number
        if is_mandatory is not None:
            module.is_mandatory = is_mandatory
        module.save()
        return module

    @staticmethod
    def delete(module: Module) -> None:
        module.delete()

    @staticmethod
    def exists(module_id: UUID) -> bool:
        return Module.objects.filter(id=module_id).exists()

    @staticmethod
    def prefetch_lessons(module_id: UUID) -> Module | None:
        try:
            return Module.objects.prefetch_related("lessons").get(id=module_id)
        except Module.DoesNotExist:
            return None
