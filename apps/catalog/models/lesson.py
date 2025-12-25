from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import BaseModel


class Lesson(BaseModel):
    module = models.ForeignKey(
        "catalog.Module", on_delete=models.CASCADE, related_name="lessons", verbose_name="Модуль"
    )
    title = models.CharField(max_length=200, verbose_name="Название урока")
    content = models.TextField(
        blank=True, help_text="Содержимое урока в формате Markdown/HTML", verbose_name="Содержимое"
    )
    video_url = models.URLField(
        blank=True, null=True, max_length=500, help_text="URL видео урока", verbose_name="URL видео"
    )
    duration_minutes = models.PositiveIntegerField(
        default=0, help_text="Длительность урока в минутах", verbose_name="Длительность (мин)"
    )
    order_number = models.PositiveIntegerField(verbose_name="Порядковый номер")
    is_mandatory = models.BooleanField(default=True, verbose_name="Обязательный")

    class Meta:
        verbose_name = "Lesson"
        verbose_name_plural = "Lessons"
        unique_together = [("module", "order_number")]
        ordering = ("module", "order_number")

    def clean(self) -> None:
        super().clean()
        if self.order_number < 1:
            raise ValidationError("Порядковый номер должен быть положительным числом.")

    def __str__(self) -> str:
        return f"{self.module.title} - {self.title}"
