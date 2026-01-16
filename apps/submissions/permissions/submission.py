from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.models import UserRole


class IsOwnerOrReadOnly(BasePermission):
    """Разрешает редактирование только владельцу submission."""

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user


class IsReviewerOrReadOnly(BasePermission):
    """Разрешает проверку только преподавателям и ревьюерам."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user_role = getattr(request.user, "role", None)  # type: ignore[attr-defined]
        return request.user.is_authenticated and user_role in (
            UserRole.INSTRUCTOR,
            UserRole.REVIEWER,
            UserRole.ADMIN,
        )
