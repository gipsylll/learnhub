from typing import Any

from rest_framework import serializers

from apps.catalog.models import Module
from apps.catalog.serializers.lesson import LessonSerializer


class ModuleSerializer(serializers.ModelSerializer[Module]):
    lessons = LessonSerializer(many=True, read_only=True)
    lessons_count = serializers.IntegerField(source="lessons.count", read_only=True)

    class Meta:
        model = Module
        fields = (
            "id",
            "course",
            "title",
            "description",
            "order_number",
            "is_mandatory",
            "lessons",
            "lessons_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class ModuleCreateUpdateSerializer(serializers.ModelSerializer[Module]):
    class Meta:
        model = Module
        fields = ("title", "description", "order_number", "is_mandatory")

    def validate_order_number(self, value: int) -> int:
        if value < 1:
            raise serializers.ValidationError("Порядковый номер должен быть положительным числом.")
        return value


def serialize_module_detail(module: Any) -> dict[str, Any]:
    lessons_data = [
        {
            "id": str(lesson.id),
            "module_id": str(lesson.module_id),
            "title": lesson.title,
            "content": lesson.content,
            "video_url": lesson.video_url or "",
            "duration_minutes": lesson.duration_minutes,
            "order_number": lesson.order_number,
            "is_mandatory": lesson.is_mandatory,
            "created_at": lesson.created_at,
            "updated_at": lesson.updated_at,
        }
        for lesson in module.lessons.all()
    ]
    return {
        "id": str(module.id),
        "course_id": str(module.course_id),
        "title": module.title,
        "description": module.description,
        "order_number": module.order_number,
        "is_mandatory": module.is_mandatory,
        "lessons": lessons_data,
        "lessons_count": len(lessons_data),
        "created_at": module.created_at,
        "updated_at": module.updated_at,
    }
