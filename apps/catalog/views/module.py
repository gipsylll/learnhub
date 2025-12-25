from uuid import UUID

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole
from apps.catalog.schemas import ModuleCreateInput, ModuleDetailOutput, ModuleUpdateInput
from apps.catalog.services import CourseService, ModuleService
from apps.core.csrf import CsrfExemptSessionAuthentication
from apps.core.utils import validate_pydantic_request


def parse_uuid(value: str | UUID) -> UUID:
    if isinstance(value, UUID):
        return value
    return UUID(str(value))


class ModuleListView(APIView):
    permission_classes = [permissions.AllowAny]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.module_service = ModuleService()

    @extend_schema(
        tags=["Catalog - Modules"],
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
        responses={200: ModuleDetailOutput, 404: OpenApiResponse(description="Курс не найден")},
        summary="Список модулей курса",
        description="Возвращает список всех модулей указанного курса",
    )
    def get(self, request: Request, course_id: str) -> Response:
        try:
            course_uuid = parse_uuid(course_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID курса"})
        try:
            CourseService().get_course(course_uuid)
        except ValueError:
            raise ValidationError({"detail": "Курс не найден"})
        modules = self.module_service.get_modules_by_course(course_uuid)
        limit = int(request.query_params.get("limit", 20))
        offset = int(request.query_params.get("offset", 0))
        limit = min(limit, 100)
        limit = max(limit, 1)
        total_count = len(modules)
        paginated_modules = modules[offset : offset + limit]
        from apps.catalog.serializers import serialize_module_detail

        modules_output = [serialize_module_detail(module) for module in paginated_modules]
        return Response({
            "count": total_count,
            "next": f"?limit={limit}&offset={offset + limit}" if offset + limit < total_count else None,
            "previous": f"?limit={limit}&offset={max(0, offset - limit)}" if offset > 0 else None,
            "results": modules_output,
        })


class ModuleListAllView(APIView):
    permission_classes = [permissions.AllowAny]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.module_service = ModuleService()

    @extend_schema(
        tags=["Catalog - Modules"],
        parameters=[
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
        responses={200: ModuleDetailOutput},
        summary="Список всех модулей",
        description="Возвращает список всех модулей. Можно фильтровать по курсу через параметр course",
    )
    def get(self, request: Request) -> Response:
        from apps.catalog.repositories import ModuleRepository

        repository = ModuleRepository()
        queryset = repository.get_all().select_related("course").prefetch_related("lessons")
        course_id = request.query_params.get("course")
        if course_id:
            try:
                queryset = repository.filter_by_course(parse_uuid(course_id))
            except (ValueError, TypeError):
                raise ValidationError({"detail": "Неверный формат ID курса"})
        limit = int(request.query_params.get("limit", 20))
        offset = int(request.query_params.get("offset", 0))
        limit = min(limit, 100)
        limit = max(limit, 1)
        total_count = queryset.count()
        paginated_modules = list(queryset[offset : offset + limit])
        from apps.catalog.serializers import serialize_module_detail

        modules_output = [serialize_module_detail(module) for module in paginated_modules]
        return Response({
            "count": total_count,
            "next": f"?limit={limit}&offset={offset + limit}" if offset + limit < total_count else None,
            "previous": f"?limit={limit}&offset={max(0, offset - limit)}" if offset > 0 else None,
            "results": modules_output,
        })


class ModuleDetailView(APIView):
    permission_classes = [permissions.AllowAny]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.module_service = ModuleService()

    @extend_schema(
        tags=["Catalog - Modules"],
        responses={200: ModuleDetailOutput, 404: OpenApiResponse(description="Модуль не найден")},
        summary="Детали модуля",
        description="Возвращает информацию о модуле со всеми уроками",
    )
    def get(self, request: Request, module_id: str) -> Response:
        try:
            module_uuid = parse_uuid(module_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID модуля"})
        try:
            module = self.module_service.get_module_with_lessons(module_uuid)
        except ValueError:
            raise ValidationError({"detail": "Модуль не найден"})
        from apps.catalog.serializers import serialize_module_detail

        module_data = serialize_module_detail(module)
        return Response(module_data)


class ModuleCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.module_service = ModuleService()
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Modules"],
        request=ModuleCreateInput,
        responses={
            201: ModuleDetailOutput,
            400: OpenApiResponse(description="Ошибка валидации"),
            403: OpenApiResponse(description="Недостаточно прав"),
            404: OpenApiResponse(description="Курс не найден"),
        },
        summary="Создание модуля",
        description="Создает новый модуль в курсе. Доступно для инструктора курса или администратора",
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
            raise ValidationError({"detail": "У вас нет прав на создание модулей в этом курсе"})
        input_data = validate_pydantic_request(ModuleCreateInput, request.data)
        try:
            module = self.module_service.create_module(course_uuid, input_data)
        except Exception as e:
            raise APIException(f"Ошибка при создании модуля: {e!s}") from e
        from apps.catalog.serializers import serialize_module_detail

        module_data = serialize_module_detail(module)
        return Response(module_data, status=status.HTTP_201_CREATED)


class ModuleUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.module_service = ModuleService()
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Modules"],
        request=ModuleUpdateInput,
        responses={
            200: ModuleDetailOutput,
            400: OpenApiResponse(description="Ошибка валидации"),
            403: OpenApiResponse(description="Недостаточно прав"),
            404: OpenApiResponse(description="Модуль не найден"),
        },
        summary="Обновление модуля",
        description="Обновляет информацию о модуле. Доступно для инструктора курса или администратора",
    )
    def patch(self, request: Request, module_id: str) -> Response:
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
            raise ValidationError({"detail": "У вас нет прав на редактирование этого модуля"})
        input_data = validate_pydantic_request(ModuleUpdateInput, request.data)
        try:
            module = self.module_service.update_module(module_uuid, input_data)
        except Exception as e:
            raise APIException(f"Ошибка при обновлении модуля: {e!s}") from e
        from apps.catalog.serializers import serialize_module_detail

        module_data = serialize_module_detail(module)
        return Response(module_data)
