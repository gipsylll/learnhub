from django.conf import settings
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from django.views.decorators.csrf import ensure_csrf_cookie
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView


@ensure_csrf_cookie
def csrf_token_view(request):
    return JsonResponse({"csrf_token": request.META.get("CSRF_COOKIE", "")})


def root_view(request):
    return JsonResponse({
        "message": "Online Course Platform API",
        "version": "1.0.0",
        "docs": "/api/docs/",
        "api": "/api/",
    })


def api_root_view(request):
    return JsonResponse({
        "message": "Online Course Platform API",
        "version": "1.0.0",
        "endpoints": {
            "accounts": "/api/accounts/",
            "catalog": "/api/catalog/",
            "enrollments": "/api/enrollments/",
            "assignments": "/api/assignments/",
            "submissions": "/api/submissions/",
            "certificates": "/api/certificates/",
            "docs": "/api/docs/",
            "schema": "/api/schema/",
        },
    })


urlpatterns = [
    path("", root_view, name="root"),
    path("admin/", admin.site.urls),
    path("api/", api_root_view, name="api-root"),
    path("api/csrf/", csrf_token_view, name="csrf-token"),
    path("api/accounts/", include("apps.accounts.urls", namespace="accounts")),
    path("api/catalog/", include("apps.catalog.urls", namespace="catalog")),
    path("api/enrollments/", include("apps.enrollments.urls", namespace="enrollments")),
    path("api/assignments/", include("apps.assignments.urls", namespace="assignments")),
    path("api/submissions/", include("apps.submissions.urls", namespace="submissions")),
    path("api/certificates/", include("apps.certificates.urls", namespace="certificates")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]

if settings.DEBUG:
    from django.conf.urls.static import static

    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
