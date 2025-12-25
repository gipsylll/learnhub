from uuid import UUID

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole
from apps.catalog.repositories import LessonRepository
from apps.catalog.schemas import LessonCreateInput, LessonDetailOutput, LessonUpdateInput
from apps.catalog.services import CourseService, LessonService, ModuleService
from apps.core.csrf import CsrfExemptSessionAuthentication
from apps.core.utils import validate_pydantic_request


def parse_uuid(value: str | UUID) -> UUID:
    if isinstance(value, UUID):
        return value
    return UUID(str(value))


class LessonListView(APIView):
    permission_classes = [permissions.AllowAny]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.lesson_service = LessonService()
        self.module_service = ModuleService()

    @extend_schema(
        tags=["Catalog - Lessons"],
        parameters=[
            OpenApiParameter(
                name="limit",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description="Количество результатов на странице (по умолчанию 20, максимум 100)",
                required=False,
            ),
            OpenApiParameter(
                name="offset",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description="Смещение для пагинации (по умолчанию 0)",
                required=False,
            ),
        ],
        responses={200: LessonDetailOutput, 404: OpenApiResponse(description="Модуль не найден")},
        summary="Список уроков модуля",
        description="Возвращает список всех уроков указанного модуля",
    )
    def get(self, request: Request, module_id: str) -> Response:
        try:
            module_uuid = parse_uuid(module_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID модуля"})
        try:
            self.module_service.get_module(module_uuid)
        except ValueError:
            raise ValidationError({"detail": "Модуль не найден"})
        lessons = self.lesson_service.get_lessons_by_module(module_uuid)
        limit = int(request.query_params.get("limit", 20))
        offset = int(request.query_params.get("offset", 0))
        limit = min(limit, 100)
        limit = max(limit, 1)
        total_count = len(lessons)
        paginated_lessons = lessons[offset : offset + limit]
        from apps.catalog.serializers import serialize_lesson_detail

        lessons_output = [serialize_lesson_detail(lesson) for lesson in paginated_lessons]
        return Response({
            "count": total_count,
            "next": f"?limit={limit}&offset={offset + limit}" if offset + limit < total_count else None,
            "previous": f"?limit={limit}&offset={max(0, offset - limit)}" if offset > 0 else None,
            "results": lessons_output,
        })


class LessonListAllView(APIView):
    permission_classes = [permissions.AllowAny]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.repository = LessonRepository()

    @extend_schema(
        tags=["Catalog - Lessons"],
        parameters=[
            OpenApiParameter(
                name="module",
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.QUERY,
                description="Фильтр по ID модуля",
                required=False,
            ),
            OpenApiParameter(
                name="course",
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.QUERY,
                description="Фильтр по ID курса",
                required=False,
            ),
            OpenApiParameter(
                name="limit",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description="Количество результатов на странице (по умолчанию 20, максимум 100)",
                required=False,
            ),
            OpenApiParameter(
                name="offset",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description="Смещение для пагинации (по умолчанию 0)",
                required=False,
            ),
        ],
        responses={200: LessonDetailOutput},
        summary="Список всех уроков",
        description="Возвращает список всех уроков. Можно фильтровать по модулю или курсу через параметры module/course",
    )
    def get(self, request: Request) -> Response:
        queryset = self.repository.get_all().select_related("module__course")
        module_id = request.query_params.get("module")
        if module_id:
            try:
                queryset = self.repository.filter_by_module(parse_uuid(module_id))
            except (ValueError, TypeError):
                raise ValidationError({"detail": "Неверный формат ID модуля"})
        course_id = request.query_params.get("course")
        if course_id:
            try:
                queryset = self.repository.filter_by_course(parse_uuid(course_id))
            except (ValueError, TypeError):
                raise ValidationError({"detail": "Неверный формат ID курса"})
        limit = int(request.query_params.get("limit", 20))
        offset = int(request.query_params.get("offset", 0))
        limit = min(limit, 100)
        limit = max(limit, 1)
        total_count = queryset.count()
        paginated_lessons = list(queryset[offset : offset + limit])
        from apps.catalog.serializers import serialize_lesson_detail

        lessons_output = [serialize_lesson_detail(lesson) for lesson in paginated_lessons]
        return Response({
            "count": total_count,
            "next": f"?limit={limit}&offset={offset + limit}" if offset + limit < total_count else None,
            "previous": f"?limit={limit}&offset={max(0, offset - limit)}" if offset > 0 else None,
            "results": lessons_output,
        })


class LessonDetailView(APIView):
    permission_classes = [permissions.AllowAny]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.lesson_service = LessonService()

    @extend_schema(
        tags=["Catalog - Lessons"],
        responses={200: LessonDetailOutput, 404: OpenApiResponse(description="Урок не найден")},
        summary="Детали урока",
        description="Возвращает полную информацию об уроке",
    )
    def get(self, request: Request, lesson_id: str) -> Response:
        try:
            lesson_uuid = parse_uuid(lesson_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID урока"})
        try:
            lesson = self.lesson_service.get_lesson(lesson_uuid)
        except ValueError:
            raise ValidationError({"detail": "Урок не найден"})
        from apps.catalog.serializers import serialize_lesson_detail

        lesson_data = serialize_lesson_detail(lesson)
        return Response(lesson_data)


class LessonCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.lesson_service = LessonService()
        self.module_service = ModuleService()
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Lessons"],
        request=LessonCreateInput,
        responses={
            201: LessonDetailOutput,
            400: OpenApiResponse(description="Ошибка валидации"),
            403: OpenApiResponse(description="Недостаточно прав"),
            404: OpenApiResponse(description="Модуль не найден"),
        },
        summary="Создание урока",
        description="Создает новый урок в модуле. Доступно для инструктора курса или администратора",
    )
    def post(self, request: Request, module_id: str) -> Response:
        try:
            module_uuid = parse_uuid(module_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID модуля"})
        try:
            module = self.module_service.get_module(module_uuid)
        except ValueError:
            raise ValidationError({"detail": "Модуль не найден"})
        course = self.course_service.get_course(module.course_id)
        if request.user.role != UserRole.ADMIN and course.instructor != request.user:
            raise ValidationError({"detail": "У вас нет прав на создание уроков в этом модуле"})
        input_data = validate_pydantic_request(LessonCreateInput, request.data)
        try:
            lesson = self.lesson_service.create_lesson(module_uuid, input_data)
        except Exception as e:
            raise APIException(f"Ошибка при создании урока: {e!s}") from e
        from apps.catalog.serializers import serialize_lesson_detail

        lesson_data = serialize_lesson_detail(lesson)
        return Response(lesson_data, status=status.HTTP_201_CREATED)


class LessonUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.lesson_service = LessonService()
        self.module_service = ModuleService()
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Lessons"],
        request=LessonUpdateInput,
        responses={
            200: LessonDetailOutput,
            400: OpenApiResponse(description="Ошибка валидации"),
            403: OpenApiResponse(description="Недостаточно прав"),
            404: OpenApiResponse(description="Урок не найден"),
        },
        summary="Обновление урока",
        description="Обновляет информацию об уроке. Доступно для инструктора курса или администратора",
    )
    def patch(self, request: Request, lesson_id: str) -> Response:
        try:
            lesson_uuid = parse_uuid(lesson_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID урока"})
        try:
            lesson = self.lesson_service.get_lesson(lesson_uuid)
        except ValueError:
            raise ValidationError({"detail": "Урок не найден"})
        module = self.module_service.get_module(lesson.module_id)
        course = self.course_service.get_course(module.course_id)
        if request.user.role != UserRole.ADMIN and course.instructor != request.user:
            raise ValidationError({"detail": "У вас нет прав на редактирование этого урока"})
        input_data = validate_pydantic_request(LessonUpdateInput, request.data)
        try:
            lesson = self.lesson_service.update_lesson(lesson_uuid, input_data)
        except Exception as e:
            raise APIException(f"Ошибка при обновлении урока: {e!s}") from e
        from apps.catalog.serializers import serialize_lesson_detail

        lesson_data = serialize_lesson_detail(lesson)
        return Response(lesson_data)
