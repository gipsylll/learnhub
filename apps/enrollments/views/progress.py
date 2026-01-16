from uuid import UUID

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import permissions
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole
from apps.core.csrf import CsrfExemptSessionAuthentication
from apps.enrollments.models import LessonProgressStatus
from apps.enrollments.serializers import serialize_lesson_progress
from apps.enrollments.services.enrollment import EnrollmentService
from apps.enrollments.services.progress import ProgressService


def parse_uuid(value: str | UUID) -> UUID:
    if isinstance(value, UUID):
        return value
    return UUID(str(value))


class LessonProgressUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.progress_service = ProgressService()
        self.enrollment_service = EnrollmentService()

    @extend_schema(
        tags=["Enrollments - Progress"],
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "progress_percentage": {"type": "integer", "minimum": 0, "maximum": 100},
                    "status": {"type": "string", "enum": ["not_started", "in_progress", "completed"]},
                },
                "required": ["progress_percentage"],
            }
        },
        responses={
            200: OpenApiResponse(description="Прогресс обновлен"),
            400: OpenApiResponse(description="Ошибка валидации"),
            404: OpenApiResponse(description="Запись или урок не найдены"),
        },
        summary="Обновление прогресса урока",
        description="Обновляет прогресс выполнения урока для записи на курс",
    )
    def patch(self, request: Request, enrollment_id: str, lesson_id: str) -> Response:
        try:
            enrollment_uuid = parse_uuid(enrollment_id)
            lesson_uuid = parse_uuid(lesson_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID"})
        enrollment = self.enrollment_service.get_enrollment(enrollment_uuid)
        if enrollment is None:
            raise ValidationError({"detail": "Запись на курс не найдена"})
        if enrollment.user != request.user and getattr(request.user, "role", None) not in (
            UserRole.ADMIN,
            UserRole.INSTRUCTOR,
        ):  # type: ignore[attr-defined]
            raise ValidationError({"detail": "У вас нет доступа к этой записи"})
        progress_percentage = request.data.get("progress_percentage")
        if progress_percentage is None:
            raise ValidationError({"detail": "Не указан progress_percentage"})
        try:
            progress_percentage = int(progress_percentage)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "progress_percentage должен быть числом"})
        status_param = request.data.get("status")
        status = None
        if status_param:
            try:
                status = LessonProgressStatus(status_param)
            except ValueError:
                raise ValidationError({"detail": f"Неверный статус: {status_param}"})
        try:
            progress = self.progress_service.update_lesson_progress(
                enrollment=enrollment, lesson_id=lesson_uuid, progress_percentage=progress_percentage, status=status
            )
        except ValueError as e:
            raise ValidationError({"detail": str(e)})
        return Response(serialize_lesson_progress(progress))


class EnrollmentProgressView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.progress_service = ProgressService()
        self.enrollment_service = EnrollmentService()

    @extend_schema(
        tags=["Enrollments - Progress"],
        responses={
            200: OpenApiResponse(description="Прогресс записи на курс"),
            404: OpenApiResponse(description="Запись не найдена"),
        },
        summary="Прогресс записи на курс",
        description="Возвращает общий прогресс выполнения курса",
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
        progress = self.progress_service.get_enrollment_progress(enrollment)
        return Response(progress)
