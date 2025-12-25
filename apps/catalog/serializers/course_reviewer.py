from rest_framework import serializers

from apps.catalog.models import CourseReviewer


class CourseReviewerSerializer(serializers.ModelSerializer[CourseReviewer]):
    reviewer_username = serializers.CharField(source="reviewer.username", read_only=True)
    reviewer_email = serializers.EmailField(source="reviewer.email", read_only=True)
    course_title = serializers.CharField(source="course.title", read_only=True)
    granted_by_username = serializers.CharField(source="granted_by.username", read_only=True, allow_null=True)

    class Meta:
        model = CourseReviewer
        fields = (
            "id",
            "course",
            "course_title",
            "reviewer",
            "reviewer_username",
            "reviewer_email",
            "granted_by",
            "granted_by_username",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "granted_by", "created_at", "updated_at")


class CourseReviewerCreateSerializer(serializers.ModelSerializer[CourseReviewer]):
    course = serializers.UUIDField()
    reviewer = serializers.UUIDField()

    class Meta:
        model = CourseReviewer
        fields = ("course", "reviewer")

    def validate_course(self, value):
        from apps.catalog.models import Course

        try:
            course = Course.objects.get(id=value)
            return course
        except Course.DoesNotExist:
            raise serializers.ValidationError("Курс не найден")

    def validate_reviewer(self, value):
        from apps.accounts.models import User

        try:
            reviewer = User.objects.get(id=value)
            return reviewer
        except User.DoesNotExist:
            raise serializers.ValidationError("Пользователь не найден")

    def validate(self, attrs):
        course = attrs.get("course")
        reviewer = attrs.get("reviewer")

        if course and reviewer:
            # Проверяем, не является ли пользователь уже инструктором курса
            if course.instructor == reviewer:
                raise serializers.ValidationError({"reviewer": "Инструктор курса уже имеет права на ревьюинг"})

            # Проверяем, нет ли уже таких прав
            if CourseReviewer.objects.filter(course=course, reviewer=reviewer).exists():
                raise serializers.ValidationError({
                    "reviewer": "У этого пользователя уже есть права на ревьюинг данного курса"
                })

        return attrs

    def create(self, validated_data):
        course = validated_data.pop("course")
        reviewer = validated_data.pop("reviewer")
        granted_by = self.context.get("request").user if self.context.get("request") else None

        return CourseReviewer.objects.create(
            course=course,
            reviewer=reviewer,
            granted_by=granted_by,
        )
