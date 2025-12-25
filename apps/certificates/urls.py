from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.certificates.views import CertificateVerifyView, CertificateViewSet

router = DefaultRouter()
router.register(r"certificates", CertificateViewSet, basename="certificate")
router.register(r"verify", CertificateVerifyView, basename="certificate-verify")

app_name = "certificates"

urlpatterns = [
    path("", include(router.urls)),
]
