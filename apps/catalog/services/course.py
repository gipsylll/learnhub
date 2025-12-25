from uuid import UUID

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import QuerySet

from apps.accounts.models import User
from apps.catalog.models import Course
from apps.catalog.repositories import CourseRepository
from apps.catalog.schemas import CourseCreateInput, CourseListFilters, CourseUpdateInput, PaginationParams, SortParams


class CourseService:
    def __init__(self, repository: CourseRepository | None = None) -> None:
        self.repository = repository or CourseRepository()

    def create_course(self, input_data: CourseCreateInput, instructor: User | None) -> Course:
        # Проверка на уникальность названия перед созданием
        if Course.objects.filter(title__iexact=input_data.title).exists():
            raise DjangoValidationError({"title": "Курс с таким названием уже существует."})

        course = self.repository.create(
            title=input_data.title,
            description=input_data.description,
            level=input_data.level,
            tags=input_data.tags,
            is_published=input_data.is_published,
            instructor=instructor,
        )
        try:
            course.full_clean()
            course.save()
        except DjangoValidationError as e:
            self.repository.delete(course)
            raise DjangoValidationError(f"Ошибка валидации курса: {e}") from e
        return course

    def update_course(self, course_id: UUID, input_data: CourseUpdateInput) -> Course:
        course = self.repository.get_by_id(course_id)
        if course is None:
            raise ValueError("Курс не найден")

        # Проверка на уникальность названия при обновлении
        if input_data.title is not None and input_data.title.strip() != course.title:
            if Course.objects.filter(title__iexact=input_data.title).exclude(id=course_id).exists():
                raise DjangoValidationError({"title": "Курс с таким названием уже существует."})

        updated_course = self.repository.update(
            course=course,
            title=input_data.title,
            description=input_data.description,
            level=input_data.level,
            tags=input_data.tags,
            is_published=input_data.is_published,
        )
        try:
            updated_course.full_clean()
            updated_course.save()
        except DjangoValidationError as e:
            raise DjangoValidationError(f"Ошибка валидации курса: {e}") from e
        return updated_course

    def get_course(self, course_id: UUID) -> Course:
        course = self.repository.get_by_id(course_id)
        if course is None:
            raise ValueError("Курс не найден")
        return course

    def get_course_with_details(self, course_id: UUID) -> Course:
        course = self.repository.prefetch_modules_and_lessons(course_id)
        if course is None:
            raise ValueError("Курс не найден")
        return course

    def publish_course(self, course_id: UUID) -> Course:
        course = self.repository.prefetch_modules_and_lessons(course_id)
        if course is None:
            raise ValueError("Курс не найден")
        if not course.modules.exists():
            raise DjangoValidationError("Нельзя опубликовать курс без модулей")
        modules_without_lessons = course.modules.filter(lessons__isnull=True)
        if modules_without_lessons.exists():
            module_titles = ", ".join(m.title for m in modules_without_lessons)
            raise DjangoValidationError(f"Модули без уроков: {module_titles}")
        return self.repository.update(course=course, is_published=True)

    def get_courses_list(
        self, filters: CourseListFilters, pagination: PaginationParams, sort: SortParams
    ) -> tuple[QuerySet[Course], int]:
        if filters.published_only:
            queryset = self.repository.get_published()
        else:
            queryset = self.repository.get_all()
        if filters.instructor:
            queryset = queryset.filter(instructor_id=filters.instructor)
        if filters.level:
            queryset = queryset.filter(level=filters.level.value)
        if filters.tags:
            queryset = queryset.filter(tags__overlap=filters.tags)
        if filters.search:
            from django.db.models import Q

            queryset = queryset.filter(Q(title__icontains=filters.search) | Q(description__icontains=filters.search))
        queryset = queryset.select_related("instructor").prefetch_related("modules")
        if sort.order_by:
            queryset = queryset.order_by(sort.order_by)
        else:
            queryset = queryset.order_by("-created_at")
        total_count = queryset.count()
        queryset = queryset[pagination.offset : pagination.offset + pagination.limit]
        return (queryset, total_count)
