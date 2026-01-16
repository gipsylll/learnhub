from typing import Literal

from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.request import Request
from rest_framework.views import View


class IsTeacherOrReadOnly(BasePermission):
    def has_permission(self, request: Request, view: View) -> Literal[True]:
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.is_staff
