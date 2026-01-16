from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models

from apps.accounts.models import User
from apps.catalog.models import Course
from apps.core.models import BaseModel


class EnrollmentStatus(models.TextChoices):
    ACTIVE = ("active", "Активен")
    COMPLETED = ("completed", "Завершен")
    DROPPED = ("dropped", "Прерван")
    FAILED = ("failed", "Не пройден")


class CourseEnrollment(BaseModel):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="course_enrollments", verbose_name="Пользователь"
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments", verbose_name="Курс")
    status = models.CharField(
        max_length=20, choices=EnrollmentStatus.choices, default=EnrollmentStatus.ACTIVE, verbose_name="Статус"
    )
    enrolled_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата записи")
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата завершения")
    final_grade = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True, verbose_name="Финальная оценка (0-100)"
    )

    class Meta:
        verbose_name = "Course Enrollment"
        verbose_name_plural = "Course Enrollments"
        unique_together = [("user", "course")]
        ordering = ("-enrolled_at",)
        indexes = [models.Index(fields=["user", "status"]), models.Index(fields=["course", "status"])]

    def clean(self) -> None:
        super().clean()
        if self.final_grade is not None:
            if self.final_grade < Decimal(0) or self.final_grade > Decimal(100):
                raise ValidationError("Финальная оценка должна быть в диапазоне от 0 до 100")
        if self.status == EnrollmentStatus.COMPLETED and self.final_grade is None:
            raise ValidationError("Для завершенного курса должна быть указана финальная оценка")

    def __str__(self) -> str:
        return f"{self.user.username} - {self.course.title} ({self.get_status_display()})"  # type: ignore[attr-defined]
