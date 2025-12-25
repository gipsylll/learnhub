from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import BaseModel


class Module(BaseModel):
    course = models.ForeignKey("catalog.Course", on_delete=models.CASCADE, related_name="modules", verbose_name="Курс")
    title = models.CharField(max_length=200, verbose_name="Название модуля")
    description = models.TextField(blank=True, verbose_name="Описание")
    order_number = models.PositiveIntegerField(verbose_name="Порядковый номер")
    is_mandatory = models.BooleanField(default=True, verbose_name="Обязательный")

    class Meta:
        verbose_name = "Module"
        verbose_name_plural = "Modules"
        unique_together = [("course", "order_number")]
        ordering = ("course", "order_number")

    def clean(self) -> None:
        super().clean()
        if self.order_number < 1:
            raise ValidationError("Порядковый номер должен быть положительным числом.")

    def __str__(self) -> str:
        return f"{self.course.title} - {self.title}"
