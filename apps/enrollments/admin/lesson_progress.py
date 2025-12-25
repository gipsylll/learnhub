from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.enrollments.models import LessonProgress


@admin.register(LessonProgress)
class LessonProgressAdmin(ModelAdmin):
    list_display = ("id", "enrollment", "lesson", "status", "progress_percentage", "started_at", "completed_at")
    list_filter = ("status", "started_at", "completed_at")
    search_fields = ("enrollment__user__username", "lesson__title", "enrollment__course__title")
    readonly_fields = ("id", "created_at", "updated_at")
    fieldsets = (
        ("Основная информация", {"fields": ("id", "enrollment", "lesson", "status", "progress_percentage")}),
        ("Даты", {"fields": ("started_at", "completed_at")}),
        ("Системная информация", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )
