from django.db import models

from apps.core.models import BaseModel


class LessonProgressStatus(models.TextChoices):
    NOT_STARTED = ("not_started", "Не начат")
    IN_PROGRESS = ("in_progress", "В процессе")
    COMPLETED = ("completed", "Завершен")


class LessonProgress(BaseModel):
    enrollment = models.ForeignKey(
        "enrollments.CourseEnrollment",
        on_delete=models.CASCADE,
        related_name="lesson_progresses",
        verbose_name="Запись на курс",
    )
    lesson = models.ForeignKey(
        "catalog.Lesson", on_delete=models.CASCADE, related_name="progresses", verbose_name="Урок"
    )
    status = models.CharField(
        max_length=20,
        choices=LessonProgressStatus.choices,
        default=LessonProgressStatus.NOT_STARTED,
        verbose_name="Статус",
    )
    started_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата начала")
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата завершения")
    progress_percentage = models.PositiveIntegerField(
        default=0, help_text="Процент выполнения урока (0-100)", verbose_name="Процент выполнения"
    )

    class Meta:
        verbose_name = "Lesson Progress"
        verbose_name_plural = "Lesson Progresses"
        unique_together = [("enrollment", "lesson")]
        ordering = ("lesson__order_number",)
        indexes = [models.Index(fields=["enrollment", "status"]), models.Index(fields=["lesson", "status"])]

    def clean(self) -> None:
        super().clean()
        from django.core.exceptions import ValidationError

        if self.progress_percentage > 100:
            raise ValidationError("Процент выполнения не может превышать 100")
        if self.status == LessonProgressStatus.COMPLETED and self.progress_percentage < 100:
            raise ValidationError("Завершенный урок должен иметь 100% прогресса")

    def __str__(self) -> str:
        return f"{self.enrollment.user.username} - {self.lesson.title} ({self.get_status_display()})"  # type: ignore[attr-defined]
