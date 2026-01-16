from django.contrib import admin
from django.contrib.admin.widgets import AdminSplitDateTime
from django.core.exceptions import ValidationError
from django.forms import ModelForm
from django.utils import timezone

from apps.assignments.models.models import Assignment


class AssignmentAdminForm(ModelForm):
    class Meta:
        model = Assignment
        fields = "__all__"
        widgets = {"due_at": AdminSplitDateTime()}

    def clean_max_points(self):
        max_points = self.cleaned_data.get("max_points")
        if max_points is None:
            raise ValidationError("Поле 'Максимальный балл' обязательно для заполнения")
        if max_points <= 0:
            raise ValidationError("max_points должен быть > 0")
        return max_points

    def clean_due_at(self):
        due_at = self.cleaned_data.get("due_at")
        if due_at is not None and due_at < timezone.now():
            raise ValidationError("Дедлайн не может быть в прошлом")
        return due_at


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    form = AssignmentAdminForm
    list_display = ("title", "description", "due_at", "max_points", "is_required")
    list_filter = ("lesson", "is_required", "due_at")
    ordering = ("due_at",)
    search_fields = ("title", "description")
    list_editable = ("max_points", "is_required")
    fieldsets = (
        ("Основная информация", {"fields": ("lesson", "title", "description")}),
        ("Оценивание", {"fields": ("max_points", "is_required")}),
        ("Дедлайн", {"fields": ("due_at",)}),
    )
