from apps.catalog.views.course import (
    CourseCreateView,
    CourseDetailView,
    CourseListView,
    CoursePublishView,
    CourseUpdateView,
)
from apps.catalog.views.course_review import (
    CourseReviewCreateView,
    CourseReviewDetailView,
    CourseReviewListView,
)
from apps.catalog.views.course_reviewer import (
    CourseReviewerCreateView,
    CourseReviewerDetailView,
    CourseReviewerListView,
)
from apps.catalog.views.course_with_tests import CourseTestsView, CourseWithTestsView
from apps.catalog.views.lesson import (
    LessonCreateView,
    LessonDetailView,
    LessonListAllView,
    LessonListView,
    LessonUpdateView,
)
from apps.catalog.views.module import (
    ModuleCreateView,
    ModuleDetailView,
    ModuleListAllView,
    ModuleListView,
    ModuleUpdateView,
)

__all__ = [
    "CourseCreateView",
    "CourseDetailView",
    "CourseListView",
    "CoursePublishView",
    "CourseReviewCreateView",
    "CourseReviewDetailView",
    "CourseReviewListView",
    "CourseReviewerCreateView",
    "CourseReviewerDetailView",
    "CourseReviewerListView",
    "CourseTestsView",
    "CourseUpdateView",
    "CourseWithTestsView",
    "LessonCreateView",
    "LessonDetailView",
    "LessonListAllView",
    "LessonListView",
    "LessonUpdateView",
    "ModuleCreateView",
    "ModuleDetailView",
    "ModuleListAllView",
    "ModuleListView",
    "ModuleUpdateView",
]
