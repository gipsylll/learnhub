from django.urls import path

from apps.enrollments.views import (
    EnrollmentCreateView,
    EnrollmentDetailView,
    EnrollmentListView,
    EnrollmentProgressView,
    LessonProgressUpdateView,
)

app_name = "enrollments"
urlpatterns = [
    path("", EnrollmentListView.as_view(), name="enrollment-list"),
    path("<uuid:enrollment_id>/", EnrollmentDetailView.as_view(), name="enrollment-detail"),
    path("create/", EnrollmentCreateView.as_view(), name="enrollment-create"),
    path("<uuid:enrollment_id>/progress/", EnrollmentProgressView.as_view(), name="enrollment-progress"),
    path(
        "<uuid:enrollment_id>/lessons/<uuid:lesson_id>/progress/",
        LessonProgressUpdateView.as_view(),
        name="lesson-progress-update",
    ),
]
