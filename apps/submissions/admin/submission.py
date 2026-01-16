from django.contrib import admin

from apps.submissions.models import AssignmentSubmission


@admin.register(AssignmentSubmission)
class AssignmentSubmissionAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "assignment", "user", "status", "score", "submitted_at", "reviewed_by")
    list_filter = ("status", "assignment", "reviewed_by")
    search_fields = ("user__username", "assignment__title", "certificate_number")
    readonly_fields = ("id", "submitted_at", "reviewed_at", "resubmission_count", "created_at", "updated_at")
    fieldsets = (
        ("Основная информация", {"fields": ("assignment", "user", "status")}),
        ("Содержимое", {"fields": ("content", "file")}),
        ("Проверка", {"fields": ("score", "feedback", "reviewed_by", "reviewed_at")}),
        ("Метаданные", {"fields": ("submitted_at", "resubmission_count", "created_at", "updated_at")}),
    )
