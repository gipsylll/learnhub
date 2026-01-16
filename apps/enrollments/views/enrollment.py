from uuid import UUID

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole
from apps.core.csrf import CsrfExemptSessionAuthentication
from apps.enrollments.models import EnrollmentStatus
from apps.enrollments.serializers import serialize_enrollment, serialize_enrollment_detail
from apps.enrollments.services.enrollment import EnrollmentService


def parse_uuid(value: str | UUID) -> UUID:
    if isinstance(value, UUID):
        return value
    return UUID(str(value))


class EnrollmentListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.enrollment_service = EnrollmentService()

    @extend_schema(
        tags=["Enrollments"],
        parameters=[
            OpenApiParameter(
                name="status",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description="Фильтр по статусу (active/completed/dropped/failed)",
                required=False,
            )
        ],
        responses={200: OpenApiResponse(description="Список записей на курсы")},
        summary="Список записей на курсы",
        description="Возвращает список записей текущего пользователя на курсы",
    )
    def get(self, request: Request) -> Response:
        status_param = request.query_params.get("status")
        status_filter = None
        if status_param:
            try:
                status_filter = EnrollmentStatus(status_param)
            except ValueError:
                raise ValidationError({"detail": f"Неверный статус: {status_param}"})
        enrollments = self.enrollment_service.get_user_enrollments(user=request.user, status=status_filter)
        return Response([serialize_enrollment(enrollment) for enrollment in enrollments])


class EnrollmentDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.enrollment_service = EnrollmentService()

    @extend_schema(
        tags=["Enrollments"],
        responses={
            200: OpenApiResponse(description="Детали записи на курс"),
            404: OpenApiResponse(description="Запись не найдена"),
        },
        summary="Детали записи на курс",
        description="Возвращает детальную информацию о записи на курс",
    )
    def get(self, request: Request, enrollment_id: str) -> Response:
        try:
            enrollment_uuid = parse_uuid(enrollment_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID записи"})
        enrollment = self.enrollment_service.get_enrollment(enrollment_uuid)
        if enrollment is None:
            raise ValidationError({"detail": "Запись на курс не найдена"})
        if enrollment.user != request.user and getattr(request.user, "role", None) not in (
            UserRole.ADMIN,
            UserRole.INSTRUCTOR,
        ):  # type: ignore[attr-defined]
            raise ValidationError({"detail": "У вас нет доступа к этой записи"})
        return Response(serialize_enrollment_detail(enrollment))


class EnrollmentCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.enrollment_service = EnrollmentService()

    @extend_schema(
        tags=["Enrollments"],
        request={
            "application/json": {
                "type": "object",
                "properties": {"course_id": {"type": "string", "format": "uuid"}},
                "required": ["course_id"],
            }
        },
        responses={
            201: OpenApiResponse(description="Запись на курс создана"),
            400: OpenApiResponse(description="Ошибка валидации"),
        },
        summary="Запись на курс",
        description="Создает новую запись на курс с проверкой prerequisites",
    )
    def post(self, request: Request) -> Response:
        if not request.user or not request.user.is_authenticated:
            from rest_framework.exceptions import AuthenticationFailed

            raise AuthenticationFailed("Требуется аутентификация для записи на курс")
        course_id = request.data.get("course_id")
        if not course_id:
            raise ValidationError({"detail": "Не указан course_id"})
        try:
            course_uuid = parse_uuid(course_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID курса"})
        from apps.catalog.models import Course

        course = Course.objects.filter(id=course_uuid).first()
        if course is None:
            raise ValidationError({"detail": "Курс не найден"})
        try:
            enrollment = self.enrollment_service.enroll_user(user=request.user, course=course)
        except ValueError as e:
            raise ValidationError({"detail": str(e)})
        return Response(serialize_enrollment_detail(enrollment), status=status.HTTP_201_CREATED)
