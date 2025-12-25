from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.models import UserRole


class IsInstructorOrAdmin(BasePermission):
    """Разрешает выдачу сертификатов только преподавателям и администраторам."""

    def has_permission(self, request, view):  # type: ignore[override]
        if request.method in SAFE_METHODS:
            return True
        if not request.user.is_authenticated:
            return False
        return request.user.role in (UserRole.INSTRUCTOR, UserRole.ADMIN)
