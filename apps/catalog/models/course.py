from django.core.exceptions import ValidationError
from django.db import models

from apps.accounts.models import User
from apps.core.models import BaseModel


class CourseLevel(models.TextChoices):
    BEGINNER = ("beginner", "Beginner")
    INTERMEDIATE = ("intermediate", "Intermediate")
    ADVANCED = ("advanced", "Advanced")


class Course(BaseModel):
    title = models.CharField(max_length=200, verbose_name="Название курса")
    description = models.TextField(blank=True, verbose_name="Описание")
    instructor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="instructed_courses",
        verbose_name="Инструктор",
    )
    is_published = models.BooleanField(default=False, verbose_name="Опубликован")
    level = models.CharField(
        max_length=20, choices=CourseLevel.choices, default=CourseLevel.BEGINNER, verbose_name="Уровень сложности"
    )
    tags = models.JSONField(default=list, blank=True, help_text="Список тегов курса", verbose_name="Теги")

    class Meta:
        verbose_name = "Course"
        verbose_name_plural = "Courses"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return self.title

    def clean(self) -> None:
        super().clean()
        if self.is_published and (not self.modules.exists()):
            raise ValidationError("Нельзя опубликовать курс без модулей.")
        # Проверка на уникальность названия курса
        existing_course = Course.objects.filter(title__iexact=self.title).exclude(id=self.id).first()
        if existing_course:
            raise ValidationError({"title": "Курс с таким названием уже существует."})


class CoursePrerequisite(BaseModel):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="prerequisites", verbose_name="Курс")
    required_course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="required_by", verbose_name="Требуемый курс"
    )

    class Meta:
        verbose_name = "Course Prerequisite"
        verbose_name_plural = "Course Prerequisites"
        unique_together = [("course", "required_course")]
        constraints = [
            models.CheckConstraint(
                check=~models.Q(course=models.F("required_course")), name="course_cannot_require_itself"
            )
        ]

    def clean(self) -> None:
        super().clean()
        if self.course == self.required_course:
            raise ValidationError("Курс не может требовать сам себя в качестве prerequisite.")

    def __str__(self) -> str:
        return f"{self.course.title} требует {self.required_course.title}"
