from rest_framework import serializers

from apps.submissions.models import AssignmentSubmission, SubmissionStatus


class SubmissionSerializer(serializers.ModelSerializer[AssignmentSubmission]):
    user_username = serializers.CharField(source="user.username", read_only=True)
    assignment_title = serializers.CharField(source="assignment.title", read_only=True)
    can_resubmit = serializers.BooleanField(read_only=True)
    is_deadline_passed = serializers.BooleanField(read_only=True)
    can_review = serializers.SerializerMethodField()

    def get_can_review(self, obj) -> bool:
        """Проверяет, может ли текущий пользователь ревьюить это submission."""
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        
        user = request.user
        from apps.submissions.services import SubmissionService
        
        # Получаем курс через assignment -> lesson -> module -> course
        try:
            course = obj.assignment.lesson.module.course
        except AttributeError:
            return False
        
        return SubmissionService._can_review_course(user, course)

    class Meta:
        model = AssignmentSubmission
        fields = [
            "id",
            "assignment",
            "assignment_title",
            "user",
            "user_username",
            "content",
            "file",
            "status",
            "submitted_at",
            "score",
            "feedback",
            "reviewed_by",
            "reviewed_at",
            "resubmission_count",
            "can_resubmit",
            "is_deadline_passed",
            "can_review",
            "created_at",
            "updated_at",
        ]
        read_only_fields = (
            "id",
            "user",
            "status",
            "submitted_at",
            "score",
            "feedback",
            "reviewed_by",
            "reviewed_at",
            "resubmission_count",
            "created_at",
            "updated_at",
        )


class SubmissionCreateUpdateSerializer(serializers.ModelSerializer[AssignmentSubmission]):
    class Meta:
        model = AssignmentSubmission
        fields = ["content", "file"]
        extra_kwargs = {
            "content": {"required": False, "allow_blank": True},
            "file": {"required": False},
        }

    def validate_file(self, value):
        if value:
            max_size = 1048576  # 1 МБ
            if value.size > max_size:
                raise serializers.ValidationError(
                    f"Размер файла не должен превышать 1 МБ. Текущий размер: {value.size / 1024:.1f} КБ"
                )
        return value

    def validate(self, attrs):
        # Валидация убрана - для черновиков разрешено пустое содержание
        # Проверка на наличие content или file происходит при submit через метод submit() модели
        return attrs


class SubmissionReviewSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=SubmissionStatus.choices)
    score = serializers.DecimalField(max_digits=5, decimal_places=2, required=False, allow_null=True)
    feedback = serializers.CharField(required=False, allow_blank=True)
