from uuid import UUID

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.services import CourseService


def parse_uuid(value: str | UUID) -> UUID:
    if isinstance(value, UUID):
        return value
    return UUID(str(value))


class CourseWithTestsView(APIView):
    permission_classes = [permissions.AllowAny]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Courses"],
        responses={
            200: OpenApiResponse(description="Полная информация о курсе с тестами"),
            404: OpenApiResponse(description="Курс не найден"),
        },
        summary="Полная информация о курсе с тестами",
        description="Возвращает полную информацию о курсе, включая модули, уроки и тесты/задания. Этот эндпоинт предназначен для получения всей информации, необходимой для обучения.",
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
        course_data["assignments"] = []
        course_data["tests"] = []
        return Response(course_data, status=status.HTTP_200_OK)


class CourseTestsView(APIView):
    permission_classes = [permissions.AllowAny]

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.course_service = CourseService()

    @extend_schema(
        tags=["Catalog - Courses"],
        responses={
            200: OpenApiResponse(description="Список тестов/заданий курса"),
            404: OpenApiResponse(description="Курс не найден"),
        },
        summary="Тесты и задания курса",
        description="Возвращает список всех тестов и заданий для курса. Группируется по модулям и урокам.",
    )
    def get(self, request: Request, course_id: str) -> Response:
        try:
            course_uuid = parse_uuid(course_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID курса"})
        try:
            course = self.course_service.get_course(course_uuid)
        except ValueError:
            raise ValidationError({"detail": "Курс не найден"})
        response_data = {
            "course_id": str(course.id),
            "course_title": course.title,
            "assignments": [],
            "tests": [],
            "note": "Тесты и задания будут доступны после реализации приложения assignments",
        }
        return Response(response_data, status=status.HTTP_200_OK)
