from typing import Any

from rest_framework import serializers

from apps.accounts.serializers import UserSerializer
from apps.catalog.models import Course, CoursePrerequisite
from apps.catalog.serializers.module import ModuleSerializer
from apps.catalog.models import CourseReview

class CoursePrerequisiteSerializer(serializers.ModelSerializer[CoursePrerequisite]):
    required_course_title = serializers.CharField(source="required_course.title", read_only=True)

    class Meta:
        model = CoursePrerequisite
        fields = ("id", "required_course", "required_course_title")


class CourseListSerializer(serializers.ModelSerializer[Course]):
    instructor_name = serializers.CharField(source="instructor.get_full_name", read_only=True)
    modules_count = serializers.IntegerField(source="modules.count", read_only=True)

    class Meta:
        model = Course
        fields = (
            "id",
            "title",
            "description",
            "instructor",
            "instructor_name",
            "is_published",
            "level",
            "tags",
            "modules_count",
            "created_at",
        )


class CourseDetailSerializer(serializers.ModelSerializer[Course]):
    instructor = UserSerializer(read_only=True)
    modules = ModuleSerializer(many=True, read_only=True)
    prerequisites = CoursePrerequisiteSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = (
            "id",
            "title",
            "description",
            "instructor",
            "is_published",
            "level",
            "tags",
            "modules",
            "prerequisites",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class CourseCreateUpdateSerializer(serializers.ModelSerializer[Course]):
    class Meta:
        model = Course
        fields = ("title", "description", "instructor", "is_published", "level", "tags")

    def validate_tags(self, value: list[str]) -> list[str]:
        if not isinstance(value, list):
            raise serializers.ValidationError("Теги должны быть списком.")
        if len(value) > 10:
            raise serializers.ValidationError("Максимальное количество тегов: 10.")
        return value


def serialize_course_detail(course: Any) -> dict[str, Any]:
    reviews = CourseReview.objects.filter(course=course)
    reviews_count = reviews.count()
    rating = None
    if reviews_count > 0:
        rating = round(sum(r.rating for r in reviews) / reviews_count, 1)
    modules_data = []
    for module in course.modules.all():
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
        modules_data.append({
            "id": module.id,
            "course_id": module.course_id,
            "title": module.title,
            "description": module.description,
            "order_number": module.order_number,
            "is_mandatory": module.is_mandatory,
            "lessons": lessons_data,
            "lessons_count": len(lessons_data),
            "created_at": module.created_at,
            "updated_at": module.updated_at,
        })
    prerequisites_data = [
        {"id": p.id, "required_course_id": p.required_course_id, "required_course_title": p.required_course.title}
        for p in course.prerequisites.all()
    ]
    return {
        "id": str(course.id),
        "title": course.title,
        "description": course.description,
        "instructor": {
            "id": str(course.instructor.id),
            "username": course.instructor.username,
            "email": course.instructor.email,
            "full_name": course.instructor.get_full_name(),
        }
        if course.instructor
        else None,
        "is_published": course.is_published,
        "level": course.level.value if hasattr(course.level, "value") else course.level,
        "tags": course.tags,
        "modules": modules_data,
        "prerequisites": prerequisites_data,
        "rating": rating,
        "reviews_count": reviews_count,
        "created_at": course.created_at,
        "updated_at": course.updated_at,
    }
