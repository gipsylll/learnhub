from apps.catalog.serializers.course import (
    CourseCreateUpdateSerializer,
    CourseDetailSerializer,
    CourseListSerializer,
    CoursePrerequisiteSerializer,
    serialize_course_detail,
)
from apps.catalog.serializers.course_review import (
    CourseReviewCreateSerializer,
    CourseReviewSerializer,
    ReviewUpdateSerializer,
)
from apps.catalog.serializers.course_reviewer import CourseReviewerCreateSerializer, CourseReviewerSerializer
from apps.catalog.serializers.lesson import LessonCreateUpdateSerializer, LessonSerializer, serialize_lesson_detail
from apps.catalog.serializers.module import ModuleCreateUpdateSerializer, ModuleSerializer, serialize_module_detail

__all__ = [
    "CourseCreateUpdateSerializer",
    "CourseDetailSerializer",
    "CourseListSerializer",
    "CoursePrerequisiteSerializer",
    "CourseReviewCreateSerializer",
    "CourseReviewSerializer",
    "CourseReviewerCreateSerializer",
    "CourseReviewerSerializer",
    "LessonCreateUpdateSerializer",
    "LessonSerializer",
    "ModuleCreateUpdateSerializer",
    "ModuleSerializer",
    "ReviewUpdateSerializer",
    "serialize_course_detail",
    "serialize_lesson_detail",
    "serialize_module_detail",
]
