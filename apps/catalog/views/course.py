from uuid import UUID

from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole
from apps.catalog.schemas import (
    CourseCreateInput,
    CourseDetailOutput,
    CourseListFilters,
    CourseListOutput,
    CourseUpdateInput,
    PaginationParams,
    SortParams,
)
from apps.catalog.services import CourseService
from apps.core.utils import validate_pydantic_request


def parse_uuid(value: str | UUID) -> UUID:
    if isinstance(value, UUID):
        return value
    return UUID(str(value))


class CourseListView(APIView):
    permission_classes = [permissions.AllowAny]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Courses"],
        parameters=[
            OpenApiParameter(
                name="published_only",
                type=OpenApiTypes.BOOL,
                location=OpenApiParameter.QUERY,
                description="Фильтр по статусу публикации (true/false)",
                required=False,
            ),
            OpenApiParameter(
                name="instructor",
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.QUERY,
                description="ID инструктора для фильтрации",
                required=False,
            ),
            OpenApiParameter(
                name="level",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description="Уровень сложности (beginner/intermediate/advanced)",
                required=False,
            ),
            OpenApiParameter(
                name="tags",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description="Теги для фильтрации (можно указать несколько)",
                required=False,
            ),
            OpenApiParameter(
                name="search",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description="Поиск по названию и описанию",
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
            OpenApiParameter(
                name="order_by",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description="Поле для сортировки (updated_at, -updated_at). По умолчанию сортировка по created_at",
                required=False,
            ),
        ],
        responses={200: CourseListOutput},
        summary="Список курсов",
        description="Возвращает список курсов с возможностью фильтрации по тегам, инструктору, уровню и статусу публикации",
    )
    def get(self, request: Request) -> Response:
        published_only_param = request.query_params.get("published_only")
        filters_data = {
            "published_only": published_only_param == "true" if published_only_param else None,
            "instructor": request.query_params.get("instructor"),
            "level": request.query_params.get("level"),
            "tags": request.query_params.getlist("tags"),
            "search": request.query_params.get("search"),
        }
        try:
            filters = CourseListFilters(**filters_data)
        except Exception as e:
            raise ValidationError({"detail": f"Ошибка валидации фильтров: {e!s}"})
        try:
            pagination = PaginationParams(
                limit=int(request.query_params.get("limit", 20)), offset=int(request.query_params.get("offset", 0))
            )
        except Exception as e:
            raise ValidationError({"detail": f"Ошибка валидации пагинации: {e!s}"})
        try:
            sort = SortParams(order_by=request.query_params.get("order_by"))
        except Exception as e:
            raise ValidationError({"detail": f"Ошибка валидации сортировки: {e!s}"})
        queryset, total_count = self.course_service.get_courses_list(filters=filters, pagination=pagination, sort=sort)
        courses = [CourseListOutput.from_model(course) for course in queryset]
        return Response({
            "count": total_count,
            "next": f"?limit={pagination.limit}&offset={pagination.offset + pagination.limit}"
            if pagination.offset + pagination.limit < total_count
            else None,
            "previous": f"?limit={pagination.limit}&offset={max(0, pagination.offset - pagination.limit)}"
            if pagination.offset > 0
            else None,
            "results": [course.model_dump() for course in courses],
        })


class CourseDetailView(APIView):
    permission_classes = [permissions.AllowAny]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Courses"],
        responses={200: CourseDetailOutput, 404: OpenApiResponse(description="Курс не найден")},
        summary="Детали курса",
        description="Возвращает полную информацию о курсе с модулями и уроками",
    )
    def get(self, request: Request, course_id: str) -> Response:
        try:
            course_uuid = parse_uuid(course_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID курса"})
        try:
            course = self.course_service.get_course_with_details(course_uuid)
        except ValueError:
            raise ValidationError({"detail": "Курс не найден"})
        from apps.catalog.serializers import serialize_course_detail

        course_data = serialize_course_detail(course)
        return Response(course_data, status=status.HTTP_200_OK)


class CourseCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Courses"],
        request=CourseCreateInput,
        responses={
            201: CourseDetailOutput,
            400: OpenApiResponse(description="Ошибка валидации"),
            403: OpenApiResponse(description="Недостаточно прав"),
        },
        summary="Создание курса",
        description="Создает новый курс. Доступно для инструкторов и администраторов",
    )
    def post(self, request: Request) -> Response:
        if request.user.role not in (UserRole.INSTRUCTOR, UserRole.ADMIN):
            raise ValidationError({"detail": "Только инструкторы и администраторы могут создавать курсы"})
        input_data = validate_pydantic_request(CourseCreateInput, request.data)
        # Устанавливаем текущего пользователя как инструктора (для инструкторов и админов)
        instructor = request.user
        try:
            course = self.course_service.create_course(input_data, instructor)
        except DjangoValidationError as e:
            if hasattr(e, "message_dict"):
                raise ValidationError(e.message_dict) from e
            raise ValidationError({"detail": str(e)}) from e
        except Exception as e:
            raise APIException(f"Ошибка при создании курса: {e!s}") from e
        from apps.catalog.serializers import serialize_course_detail

        course_data = serialize_course_detail(course)
        return Response(course_data, status=status.HTTP_201_CREATED)


class CourseUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Courses"],
        request=CourseUpdateInput,
        responses={
            200: CourseDetailOutput,
            400: OpenApiResponse(description="Ошибка валидации"),
            403: OpenApiResponse(description="Недостаточно прав"),
            404: OpenApiResponse(description="Курс не найден"),
        },
        summary="Обновление курса",
        description="Обновляет информацию о курсе. Доступно только для инструктора курса или администратора",
    )
    def patch(self, request: Request, course_id: str) -> Response:
        try:
            course_uuid = parse_uuid(course_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID курса"})
        try:
            course = self.course_service.get_course(course_uuid)
        except ValueError:
            raise ValidationError({"detail": "Курс не найден"})
        if request.user.role != UserRole.ADMIN and course.instructor != request.user:
            raise ValidationError({"detail": "У вас нет прав на редактирование этого курса"})
        input_data = validate_pydantic_request(CourseUpdateInput, request.data)
        try:
            course = self.course_service.update_course(course_uuid, input_data)
        except DjangoValidationError as e:
            if hasattr(e, "message_dict"):
                raise ValidationError(e.message_dict) from e
            raise ValidationError({"detail": str(e)}) from e
        except Exception as e:
            raise APIException(f"Ошибка при обновлении курса: {e!s}") from e
        from apps.catalog.serializers import serialize_course_detail

        course_data = serialize_course_detail(course)
        return Response(course_data)


class CoursePublishView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Courses"],
        request=None,
        responses={
            200: CourseDetailOutput,
            400: OpenApiResponse(description="Ошибка валидации"),
            403: OpenApiResponse(description="Недостаточно прав"),
            404: OpenApiResponse(description="Курс не найден"),
        },
        summary="Публикация курса",
        description="Публикует курс. Курс должен содержать хотя бы один модуль с хотя бы одним уроком",
    )
    def post(self, request: Request, course_id: str) -> Response:
        try:
            course_uuid = parse_uuid(course_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID курса"})
        try:
            course = self.course_service.get_course(course_uuid)
        except ValueError:
            raise ValidationError({"detail": "Курс не найден"})
        if request.user.role != UserRole.ADMIN and course.instructor != request.user:
            raise ValidationError({"detail": "У вас нет прав на публикацию этого курса"})
        try:
            course = self.course_service.publish_course(course_uuid)
        except DjangoValidationError as e:
            raise ValidationError({"detail": str(e)})
        except Exception as e:
            raise APIException(f"Ошибка при публикации курса: {e!s}") from e
        from apps.catalog.serializers import serialize_course_detail

        course_data = serialize_course_detail(course)
        return Response(course_data)
