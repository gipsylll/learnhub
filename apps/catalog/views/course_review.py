from uuid import UUID

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import permissions, serializers, status
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.models import CourseReview
from apps.catalog.serializers.course_review import (
    CourseReviewCreateSerializer,
    CourseReviewSerializer,
    ReviewUpdateSerializer,
)


def parse_uuid(value: str | UUID) -> UUID:
    if isinstance(value, UUID):
        return value
    return UUID(str(value))


class CourseReviewListView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Catalog - Course Reviews"],
        parameters=[
            OpenApiParameter(
                name="course",
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.QUERY,
                description="Фильтр по ID курса",
                required=False,
            ),
        ],
        responses={200: CourseReviewSerializer(many=True)},
        summary="Список отзывов",
        description="Возвращает список отзывов о курсах",
    )
    def get(self, request: Request) -> Response:
        queryset = CourseReview.objects.select_related("user", "user__profile", "course").all()
        course_id = request.query_params.get("course")
        if course_id:
            try:
                course_uuid = parse_uuid(course_id)
                queryset = queryset.filter(course_id=course_uuid)
            except (ValueError, TypeError):
                raise ValidationError({"detail": "Неверный формат ID курса"})
        reviews = queryset.order_by("-created_at")
        serializer = CourseReviewSerializer(reviews, many=True, context={"request": request})
        return Response(serializer.data)


class CourseReviewCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Catalog - Course Reviews"],
        request=CourseReviewCreateSerializer,
        responses={
            201: CourseReviewSerializer,
            400: OpenApiResponse(description="Ошибка валидации"),
            401: OpenApiResponse(description="Пользователь не аутентифицирован"),
        },
        summary="Создать отзыв",
        description="Создает новый отзыв о курсе",
    )
    def post(self, request: Request) -> Response:
        serializer = CourseReviewCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        try:
            review_obj = serializer.save()
            # Используем select_related для оптимизации запросов
            review = CourseReview.objects.select_related("user", "user__profile", "course").get(id=review_obj.id)  # type: ignore[attr-defined]
        except serializers.ValidationError as e:
            # Если ошибка из create() метода serializer
            raise ValidationError(e.detail if hasattr(e, "detail") else str(e))

        result_serializer = CourseReviewSerializer(review, context={"request": request})
        return Response(result_serializer.data, status=status.HTTP_201_CREATED)


class CourseReviewDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Catalog - Course Reviews"],
        responses={
            200: CourseReviewSerializer,
            404: OpenApiResponse(description="Отзыв не найден"),
        },
        summary="Детали отзыва",
        description="Возвращает детальную информацию об отзыве",
    )
    def get(self, request: Request, review_id: str) -> Response:
        try:
            review_uuid = parse_uuid(review_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID отзыва"})
        try:
            review = CourseReview.objects.select_related("user", "user__profile", "course").get(id=review_uuid)
        except CourseReview.DoesNotExist:
            raise ValidationError({"detail": "Отзыв не найден"})
        serializer = CourseReviewSerializer(review, context={"request": request})
        return Response(serializer.data)

    @extend_schema(
        tags=["Catalog - Course Reviews"],
        request=CourseReviewCreateSerializer,
        responses={
            200: CourseReviewSerializer,
            400: OpenApiResponse(description="Ошибка валидации"),
            403: OpenApiResponse(description="Недостаточно прав"),
            404: OpenApiResponse(description="Отзыв не найден"),
        },
        summary="Обновить отзыв",
        description="Обновляет отзыв (только свой)",
    )
    def patch(self, request: Request, review_id: str) -> Response:
        try:
            review_uuid = parse_uuid(review_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID отзыва"})
        try:
            review = CourseReview.objects.select_related("user", "user__profile", "course").get(id=review_uuid)
        except CourseReview.DoesNotExist:
            raise ValidationError({"detail": "Отзыв не найден"})

        if review.user != request.user:
            raise ValidationError({"detail": "Вы можете редактировать только свои отзывы"})

        update_serializer = ReviewUpdateSerializer(
            review, data=request.data, partial=True, context={"request": request}
        )
        update_serializer.is_valid(raise_exception=True)
        update_serializer.save()

        # Используем select_related для оптимизации запросов
        review.refresh_from_db()
        review = CourseReview.objects.select_related("user", "user__profile", "course").get(id=review.id)

        result_serializer = CourseReviewSerializer(review, context={"request": request})
        return Response(result_serializer.data)

    @extend_schema(
        tags=["Catalog - Course Reviews"],
        responses={
            204: OpenApiResponse(description="Отзыв удален"),
            403: OpenApiResponse(description="Недостаточно прав"),
            404: OpenApiResponse(description="Отзыв не найден"),
        },
        summary="Удалить отзыв",
        description="Удаляет отзыв (только свой)",
    )
    def delete(self, request: Request, review_id: str) -> Response:
        try:
            review_uuid = parse_uuid(review_id)
        except (ValueError, TypeError):
            raise ValidationError({"detail": "Неверный формат ID отзыва"})
        try:
            review = CourseReview.objects.select_related("user", "user__profile", "course").get(id=review_uuid)
        except CourseReview.DoesNotExist:
            raise ValidationError({"detail": "Отзыв не найден"})

        if review.user != request.user:
            raise ValidationError({"detail": "Вы можете удалять только свои отзывы"})

        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
