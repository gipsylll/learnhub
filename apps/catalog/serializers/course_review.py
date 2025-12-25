from rest_framework import serializers

from apps.catalog.models import CourseReview


class CourseReviewSerializer(serializers.ModelSerializer[CourseReview]):
    user_username = serializers.CharField(source="user.username", read_only=True)
    user_avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = CourseReview
        fields = (
            "id",
            "course",
            "user",
            "user_username",
            "user_avatar_url",
            "rating",
            "comment",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "user", "created_at", "updated_at")

    def get_user_avatar_url(self, obj):
        try:
            # Проверяем, есть ли профиль и аватар
            if hasattr(obj.user, "profile") and obj.user.profile and obj.user.profile.avatar:
                request = self.context.get("request")
                if request:
                    return request.build_absolute_uri(obj.user.profile.avatar.url)
                # Если нет request context, формируем URL относительно MEDIA_URL

                if obj.user.profile.avatar.url.startswith("/"):
                    return obj.user.profile.avatar.url
                return f"/media/{obj.user.profile.avatar.url}"
        except AttributeError:
            pass
        return None


class CourseReviewCreateSerializer(serializers.ModelSerializer[CourseReview]):
    course = serializers.UUIDField()

    class Meta:
        model = CourseReview
        fields = ("course", "rating", "comment")

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Оценка должна быть от 1 до 5")
        return value

    def validate_course(self, value):
        from apps.catalog.models import Course

        try:
            course = Course.objects.get(id=value)
            return course
        except Course.DoesNotExist:
            raise serializers.ValidationError("Курс не найден")

    def create(self, validated_data):
        course = validated_data.pop("course")
        user = self.context["request"].user
        comment = validated_data.get("comment", "")

        # Проверяем, что отзыв еще не существует
        existing_review = CourseReview.objects.filter(course=course, user=user).first()
        if existing_review:
            raise serializers.ValidationError({"detail": "Вы уже оставили отзыв на этот курс"})

        review = CourseReview.objects.create(
            course=course,
            user=user,
            rating=validated_data["rating"],
            comment=comment if comment else "",
        )
        return review


class ReviewUpdateSerializer(serializers.ModelSerializer[CourseReview]):
    class Meta:
        model = CourseReview
        fields = ("rating", "comment")
        extra_kwargs = {
            "rating": {"required": False},
            "comment": {"required": False, "allow_blank": True},
        }

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Оценка должна быть от 1 до 5")
        return value
