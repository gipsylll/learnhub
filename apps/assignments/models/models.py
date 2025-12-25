from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.catalog.models import Lesson
from apps.core.models.base import BaseModel


class AssignmentQuerySet(models.QuerySet):
    def alive(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)


class AssignmentManager(models.Manager):
    def get_queryset(self):
        return AssignmentQuerySet(self.model, using=self._db).alive()

    def alive(self):
        return self.get_queryset().alive()

    def deleted(self):
        return self.get_queryset().deleted()


class Assignment(BaseModel):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="assignments", verbose_name="Урок")
    title = models.CharField(max_length=255, verbose_name="Название задания")
    description = models.TextField(blank=True, verbose_name="Описание задания")
    due_at = models.DateTimeField(verbose_name="Дедлайн сдачи", null=True, blank=True)
    max_points = models.PositiveIntegerField(verbose_name="Максимальный балл")
    is_required = models.BooleanField(default=False, verbose_name="Обязательно")
    is_deleted = models.BooleanField(default=False, verbose_name="Удалено")
    objects = AssignmentManager()

    class Meta(BaseModel.Meta):
        verbose_name = "Задание"
        verbose_name_plural = "Задания"
        ordering = ["due_at"]

    def __str__(self) -> str:
        if self.due_at:
            return f"{self.title} (до {self.due_at:%d.%m.%Y %H:%M})"
        return f"{self.title} (дедлайн не установлен)"

    def clean(self):
        super().clean()
        if self.max_points <= 0:
            raise ValidationError("max_points должен быть > 0")
        if self.due_at is not None and self.due_at < timezone.now():
            raise ValidationError("Дедлайн не может быть в прошлом")

    def delete(self, using=None, keep_parents=False):
        if self.is_deleted:
            return (0, {})
        self.is_deleted = True
        self.save(update_fields=["is_deleted"])
        return (1, {self._meta.label: 1})

    @property
    def is_deadline_passed(self) -> bool:
        if self.due_at is None:
            return False
        return timezone.now() > self.due_at
