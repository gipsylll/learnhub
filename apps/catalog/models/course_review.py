from django.core.exceptions import ValidationError
from django.db import models

from apps.accounts.models import User
from apps.catalog.models.course import Course
from apps.core.models import BaseModel


class CourseReview(BaseModel):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="reviews", verbose_name="Курс")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="course_reviews", verbose_name="Пользователь")
    rating = models.PositiveIntegerField(verbose_name="Оценка", help_text="Оценка от 1 до 5")
    comment = models.TextField(blank=True, verbose_name="Комментарий")

    class Meta:
        verbose_name = "Отзыв о курсе"
        verbose_name_plural = "Отзывы о курсах"
        unique_together = [("course", "user")]
        ordering = ("-created_at",)

    def clean(self) -> None:
        super().clean()
        if self.rating < 1 or self.rating > 5:
            raise ValidationError("Оценка должна быть от 1 до 5")

    def __str__(self) -> str:
        return f"{self.user.username} - {self.course.title} ({self.rating}/5)"
