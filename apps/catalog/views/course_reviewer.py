from uuid import UUID

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole
from apps.catalog.models import CourseReviewer
from apps.catalog.serializers.course_reviewer import CourseReviewerCreateSerializer, CourseReviewerSerializer


def parse_uuid(value: str | UUID) -> UUID:
    if isinstance(value, UUID):
        return value
    return UUID(str(value))


class CourseReviewerListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Catalog - Course Reviewers"],
        parameters=[
            OpenApiParameter(
                name="course",
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.QUERY,
                description="Фильтр по ID курса",
                required=False,
            ),
        ],
        responses={200: CourseReviewerSerializer(many=True)},
        summary="Список ревьюеров курсов",
        description="Возвращает список ревьюеров курсов. Доступно для инструкторов курсов и администраторов",
    )
    def get(self, request: Request) -> Response:
        queryset = CourseReviewer.objects.select_related("course", "reviewer", "granted_by").all()
        course_id = request.query_params.get("course")

        # Инструкторы могут видеть только ревьюеров своих курсов
        if request.user.role == UserRole.INSTRUCTOR:
            queryset = queryset.filter(course__instructor=request.user)
        elif request.user.role != UserRole.ADMIN:
            raise ValidationError({"detail": "Недостаточно прав"})

        if course_id:
            try:
                course_uuid = parse_uuid(course_id)
                queryset = queryset.filter(course_id=course_uuid)
            except (ValueError, TypeError):
                raise ValidationError({"detail": "Неверный формат ID курса"})

        reviewers = queryset.order_by("-created_at")
        serializer = CourseReviewerSerializer(reviewers, many=True, context={"request": request})
        return Response(serializer.data)


class CourseReviewerCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Catalog - Course Reviewers"],
        request=CourseReviewerCreateSerializer,
        responses={
            201: CourseReviewerSerializer,
            400: OpenApiResponse(description="Ошибка валидации"),
            401: OpenApiResponse(description="Пользователь не аутентифицирован"),
            403: OpenApiResponse(description="Недостаточно прав"),
        },
        summary="Выдать права ревьюера",
        description="Выдает права на ревьюинг заданий курса. Доступно для инструкторов курса и администраторов",
    )
    def post(self, request: Request) -> Response:
        serializer = CourseReviewerCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        course = serializer.validated_data["course"]

        # Проверяем права: инструктор курса или администратор
        if request.user.role != UserRole.ADMIN and course.instructor != request.user:
            raise ValidationError({"detail": "Вы можете выдавать права только для своих курсов"})

        reviewer = serializer.save()
        result_serializer = CourseReviewerSerializer(reviewer, context={"request": request})
        return Response(result_serializer.data, status=status.HTTP_201_CREATED)


class CourseReviewerDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Catalog - Course Reviewers"],
        responses={
            200: CourseReviewerSerializer,
            404: OpenApiResponse(description="Права не найдены"),
        },
        summary="Детали прав ревьюера",
        description="Возвращает детальную информацию о правах ревьюера",
    )
    def get(self, request: Request, reviewer_id: str) -> Response:
        try:
            reviewer_uuid = parse_uuid(reviewer_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID"})

        try:
            reviewer = CourseReviewer.objects.select_related("course", "reviewer", "granted_by").get(id=reviewer_uuid)
        except CourseReviewer.DoesNotExist:
            raise ValidationError({"detail": "Права не найдены"})

        # Проверяем права доступа
        if request.user.role != UserRole.ADMIN and reviewer.course.instructor != request.user:
            raise ValidationError({"detail": "Недостаточно прав"})

        serializer = CourseReviewerSerializer(reviewer, context={"request": request})
        return Response(serializer.data)

    @extend_schema(
        tags=["Catalog - Course Reviewers"],
        responses={
            204: OpenApiResponse(description="Права удалены"),
            403: OpenApiResponse(description="Недостаточно прав"),
            404: OpenApiResponse(description="Права не найдены"),
        },
        summary="Отозвать права ревьюера",
        description="Отзывает права на ревьюинг заданий курса. Доступно для инструкторов курса и администраторов",
    )
    def delete(self, request: Request, reviewer_id: str) -> Response:
        try:
            reviewer_uuid = parse_uuid(reviewer_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID"})

        try:
            reviewer = CourseReviewer.objects.get(id=reviewer_uuid)
        except CourseReviewer.DoesNotExist:
            raise ValidationError({"detail": "Права не найдены"})

        # Проверяем права доступа
        if request.user.role != UserRole.ADMIN and reviewer.course.instructor != request.user:
            raise ValidationError({"detail": "Вы можете отзывать права только для своих курсов"})

        reviewer.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
