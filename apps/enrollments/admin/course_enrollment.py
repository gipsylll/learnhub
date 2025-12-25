from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.enrollments.models import CourseEnrollment


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(ModelAdmin):
    list_display = ("id", "user", "course", "status", "enrolled_at", "completed_at", "final_grade")
    list_filter = ("status", "enrolled_at", "completed_at")
    search_fields = ("user__username", "user__email", "course__title")
    readonly_fields = ("id", "enrolled_at", "created_at", "updated_at")
    fieldsets = (
        ("Основная информация", {"fields": ("id", "user", "course", "status")}),
        ("Даты", {"fields": ("enrolled_at", "completed_at")}),
        ("Оценка", {"fields": ("final_grade",), "description": "Финальная оценка должна быть в диапазоне от 0 до 100"}),
        ("Системная информация", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )
