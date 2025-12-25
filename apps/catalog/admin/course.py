from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from apps.catalog.models import Course, CoursePrerequisite, CourseReview, CourseReviewer, Lesson, Module


class LessonInline(TabularInline):
    model = Lesson
    extra = 0
    fields = ("title", "order_number", "is_mandatory", "duration_minutes")
    ordering = ("order_number",)


class ModuleInline(TabularInline):
    model = Module
    extra = 0
    fields = ("title", "order_number", "is_mandatory")
    ordering = ("order_number",)
    show_change_link = True


class CoursePrerequisiteInline(TabularInline):
    model = CoursePrerequisite
    fk_name = "course"
    extra = 0
    fields = ("required_course",)
    verbose_name = "Prerequisite"
    verbose_name_plural = "Prerequisites"


@admin.register(Course)
class CourseAdmin(ModelAdmin):
    list_display = ("title", "instructor", "level", "is_published", "modules_count", "created_at")
    list_filter = ("is_published", "level", "created_at")
    search_fields = ("title", "description")
    readonly_fields = ("id", "created_at", "updated_at")
    fieldsets = (
        ("Основная информация", {"fields": ("id", "title", "description", "instructor", "level")}),
        ("Настройки", {"fields": ("is_published", "tags")}),
        ("Метаданные", {"fields": ("created_at", "updated_at")}),
    )
    inlines = [ModuleInline, CoursePrerequisiteInline]
    filter_horizontal = ()

    def modules_count(self, obj: Course) -> int:
        return obj.modules.count()

    modules_count.short_description = "Модулей"


@admin.register(Module)
class ModuleAdmin(ModelAdmin):
    list_display = ("title", "course", "order_number", "is_mandatory", "lessons_count")
    list_filter = ("is_mandatory", "course")
    search_fields = ("title", "description", "course__title")
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = [LessonInline]

    def lessons_count(self, obj: Module) -> int:
        return obj.lessons.count()

    lessons_count.short_description = "Уроков"


@admin.register(Lesson)
class LessonAdmin(ModelAdmin):
    list_display = ("title", "module", "order_number", "is_mandatory", "duration_minutes")
    list_filter = ("is_mandatory", "module__course")
    search_fields = ("title", "content", "module__title")
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(CourseReview)
class CourseReviewAdmin(ModelAdmin):
    list_display = ("user", "course", "rating", "created_at")
    list_filter = ("rating", "created_at", "course")
    search_fields = ("user__username", "course__title", "comment")
    readonly_fields = ("id", "created_at", "updated_at")
    fieldsets = (
        ("Основная информация", {"fields": ("id", "course", "user", "rating")}),
        ("Комментарий", {"fields": ("comment",)}),
        ("Метаданные", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(CourseReviewer)
class CourseReviewerAdmin(ModelAdmin):
    list_display = ("reviewer", "course", "granted_by", "created_at")
    list_filter = ("course", "created_at")
    search_fields = ("reviewer__username", "course__title", "granted_by__username")
    readonly_fields = ("id", "created_at", "updated_at")
    fieldsets = (
        ("Основная информация", {"fields": ("id", "course", "reviewer", "granted_by")}),
        ("Метаданные", {"fields": ("created_at", "updated_at")}),
    )
