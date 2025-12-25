from typing import Any

from rest_framework import serializers

from apps.catalog.models import Lesson


class LessonSerializer(serializers.ModelSerializer[Lesson]):
    class Meta:
        model = Lesson
        fields = (
            "id",
            "module",
            "title",
            "content",
            "video_url",
            "duration_minutes",
            "order_number",
            "is_mandatory",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class LessonCreateUpdateSerializer(serializers.ModelSerializer[Lesson]):
    class Meta:
        model = Lesson
        fields = ("title", "content", "video_url", "duration_minutes", "order_number", "is_mandatory")

    def validate_order_number(self, value: int) -> int:
        if value < 1:
            raise serializers.ValidationError("Порядковый номер должен быть положительным числом.")
        return value

    def validate_duration_minutes(self, value: int) -> int:
        if value < 0:
            raise serializers.ValidationError("Длительность не может быть отрицательной.")
        return value


def serialize_lesson_detail(lesson: Any) -> dict[str, Any]:
    return {
        "id": str(lesson.id),
        "module_id": str(lesson.module_id),
        "title": lesson.title,
        "content": lesson.content,
        "video_url": lesson.video_url or "",
        "duration_minutes": lesson.duration_minutes,
        "order_number": lesson.order_number,
        "is_mandatory": lesson.is_mandatory,
        "created_at": lesson.created_at.isoformat(),
        "updated_at": lesson.updated_at.isoformat(),
    }
