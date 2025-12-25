from django.core.exceptions import ValidationError
from django.db import models

from apps.accounts.models import User
from apps.catalog.models.course import Course
from apps.core.models import BaseModel


class CourseReviewer(BaseModel):
    """Модель для управления правами ревьюеров на курсы."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="reviewers", verbose_name="Курс")
    reviewer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="reviewer_courses", verbose_name="Ревьюер"
    )
    granted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_reviewer_permissions",
        verbose_name="Права выданы",
        help_text="Пользователь, который выдал права на ревьюинг",
    )

    class Meta:
        verbose_name = "Ревьюер курса"
        verbose_name_plural = "Ревьюеры курсов"
        unique_together = [("course", "reviewer")]
        ordering = ("-created_at",)

    def clean(self) -> None:
        super().clean()
        # Проверяем, что ревьюер не является инструктором курса (они и так имеют права)
        if self.course.instructor == self.reviewer:
            raise ValidationError("Инструктор курса уже имеет права на ревьюинг")

    def __str__(self) -> str:
        return f"{self.reviewer.username} - {self.course.title}"
