from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.submissions.views import SubmissionReviewView, SubmissionViewSet

router = DefaultRouter()
router.register(r"submissions", SubmissionViewSet, basename="submission")
router.register(r"submissions-review", SubmissionReviewView, basename="submission-review")

app_name = "submissions"

urlpatterns = [
    path("", include(router.urls)),
]
