from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.request import Request
from rest_framework.views import View

from apps.accounts.models import UserRole


class IsTeacherOrReadOnly(BasePermission):
    def has_permission(self, request: Request, view: View) -> bool:  # type: ignore[override]
        if request.method in SAFE_METHODS:
            return True
        if not request.user.is_authenticated:
            return False
        user_role = getattr(request.user, "role", None)  # type: ignore[attr-defined]
        # Разрешаем создание/редактирование заданий админам и инструкторам
        return user_role in (UserRole.ADMIN, UserRole.INSTRUCTOR) or request.user.is_staff

    def has_object_permission(self, request: Request, view: View, obj) -> bool:  # type: ignore[override]
        if request.method in SAFE_METHODS:
            return True
        if not request.user.is_authenticated:
            return False
        user_role = getattr(request.user, "role", None)  # type: ignore[attr-defined]
        if user_role == UserRole.ADMIN or request.user.is_staff:
            return True
        if user_role == UserRole.INSTRUCTOR:
            # Инструктор может редактировать задания только для своих курсов
            course = obj.lesson.module.course
            return course.instructor == request.user
        return False
