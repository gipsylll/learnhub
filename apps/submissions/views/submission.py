from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.mixins import ListModelMixin
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import UserRole
from apps.assignments.models import Assignment
from apps.catalog.models import Course, Lesson
from apps.submissions.models import AssignmentSubmission, SubmissionStatus
from apps.submissions.permissions import IsOwnerOrReadOnly, IsReviewerOrReadOnly
from apps.submissions.serializers import (
    SubmissionCreateUpdateSerializer,
    SubmissionReviewSerializer,
    SubmissionSerializer,
)
from apps.submissions.services import SubmissionService


class SubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = SubmissionSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
    service = SubmissionService()

    def get_queryset(self):  # type: ignore[override]
        user = self.request.user
        queryset = None

        user_role = getattr(user, "role", None)  # type: ignore[attr-defined]
        if user_role == UserRole.ADMIN:
            queryset = AssignmentSubmission.objects.all()

        elif user_role == UserRole.REVIEWER:
            # Глобальные ревьюеры видят все submissions
            queryset = AssignmentSubmission.objects.all()

        elif user_role == UserRole.INSTRUCTOR:
            # Инструкторы видят submissions своих курсов и курсов, где они ревьюеры

            # Получаем курсы, где пользователь инструктор
            instructor_courses = getattr(user, "instructed_courses", None)  # type: ignore[attr-defined]
            if instructor_courses:
                instructor_courses = instructor_courses.all()
            else:
                instructor_courses = Course.objects.none()

            # Получаем курсы, где пользователь ревьюер
            reviewer_courses = Course.objects.filter(reviewers__reviewer=user)

            # Объединяем курсы
            all_courses = instructor_courses.union(reviewer_courses, all=False)

            # Получаем все lessons этих курсов
            lessons = Lesson.objects.filter(module__course__in=all_courses)

            # Получаем assignments этих lessons
            assignments = Assignment.objects.filter(lesson__in=lessons)

            queryset = AssignmentSubmission.objects.filter(assignment__in=assignments)

        else:
            # Студенты видят все свои submissions (черновики и отправленные)
            queryset = AssignmentSubmission.objects.filter(user=user)

        # Фильтрация по assignment из query параметров
        assignment_id = getattr(self.request, "query_params", {}).get("assignment")  # type: ignore[attr-defined]
        if assignment_id:
            try:
                queryset = queryset.filter(assignment_id=assignment_id)
            except (ValueError, TypeError):
                # Если assignment_id невалидный, игнорируем фильтр
                pass

        # Применяем сортировку
        if not queryset.query.order_by:
            queryset = queryset.order_by("-submitted_at", "-created_at")

        return queryset

    def get_serializer_class(self):  # type: ignore[override]
        if self.action in ("create", "update", "partial_update"):
            return SubmissionCreateUpdateSerializer
        return SubmissionSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context

    def create(self, request, *args, **kwargs):
        assignment_id = request.data.get("assignment")
        if not assignment_id:
            return Response({"assignment": "Это поле обязательно."}, status=status.HTTP_400_BAD_REQUEST)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            submission = self.service.create_submission(
                assignment_id=assignment_id,
                user=request.user,
                content=serializer.validated_data.get("content", ""),
                file=serializer.validated_data.get("file"),
            )
            result_serializer = SubmissionSerializer(submission, context={"request": request})
            headers = self.get_success_headers(result_serializer.data)
            return Response(result_serializer.data, status=status.HTTP_201_CREATED, headers=headers)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        if instance.status != SubmissionStatus.DRAFT:
            return Response({"detail": "Можно обновлять только черновики."}, status=status.HTTP_400_BAD_REQUEST)
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        try:
            updated = self.service.update_submission(
                submission_id=instance.id,
                user=request.user,
                content=serializer.validated_data.get("content"),
                file=serializer.validated_data.get("file"),
            )
            result_serializer = SubmissionSerializer(updated, context={"request": request})
            return Response(result_serializer.data)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        """Отправляет submission на проверку."""
        submission = self.get_object()
        try:
            updated = self.service.submit_submission(submission.id, request.user)
            serializer = self.get_serializer(updated, context={"request": request})
            return Response(serializer.data)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"])
    def resubmit(self, request, pk=None):
        """Пересдаёт submission."""
        submission = self.get_object()
        serializer = SubmissionCreateUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            updated = self.service.resubmit(
                submission_id=submission.id,
                user=request.user,
                content=serializer.validated_data.get("content"),
                file=serializer.validated_data.get("file"),
            )
            result_serializer = self.get_serializer(updated, context={"request": request})
            return Response(result_serializer.data)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class SubmissionReviewView(ListModelMixin, viewsets.GenericViewSet):
    serializer_class = SubmissionReviewSerializer
    permission_classes = [IsAuthenticated, IsReviewerOrReadOnly]
    service = SubmissionService()

    def get_queryset(self):  # type: ignore[override]
        user = self.request.user
        base_queryset = AssignmentSubmission.objects.filter(
            status__in=(SubmissionStatus.SUBMITTED, SubmissionStatus.UNDER_REVIEW)
        )

        user_role = getattr(user, "role", None)  # type: ignore[attr-defined]
        if user_role == UserRole.ADMIN:
            return base_queryset

        if user_role == UserRole.REVIEWER:
            # Глобальные ревьюеры видят все submissions
            return base_queryset

        if user_role == UserRole.INSTRUCTOR:
            # Инструкторы видят submissions своих курсов и курсов, где они ревьюеры

            # Получаем курсы, где пользователь инструктор
            instructed_courses_attr = getattr(user, "instructed_courses", None)  # type: ignore[attr-defined]
            instructor_courses = instructed_courses_attr.all() if instructed_courses_attr else Course.objects.none()

            # Получаем курсы, где пользователь ревьюер
            reviewer_courses = Course.objects.filter(reviewers__reviewer=user)

            # Объединяем курсы
            all_courses = instructor_courses.union(reviewer_courses, all=False)

            # Получаем все lessons этих курсов
            lessons = Lesson.objects.filter(module__course__in=all_courses)

            # Получаем assignments этих lessons
            assignments = Assignment.objects.filter(lesson__in=lessons)

            return base_queryset.filter(assignment__in=assignments)

        return base_queryset.none()

    def get_serializer_class(self):  # type: ignore[override]
        if self.action == "list":
            return SubmissionSerializer
        return SubmissionReviewSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context

    @action(detail=True, methods=["post"])
    def review(self, request, pk=None):
        """Проверяет submission."""
        submission = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            reviewed = self.service.review_submission(
                submission_id=submission.id,
                reviewer=request.user,
                status=serializer.validated_data["status"],
                score=serializer.validated_data.get("score"),
                feedback=serializer.validated_data.get("feedback", ""),
            )
            result_serializer = SubmissionSerializer(reviewed, context={"request": request})
            return Response(result_serializer.data)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
