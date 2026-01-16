from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.accounts.models import User
from apps.assignments.models import Assignment
from apps.core.models import BaseModel


def submission_file_path(instance: "AssignmentSubmission", filename: str) -> str:
    # Используем короткие версии UUID для уменьшения длины пути
    assignment_short = str(instance.assignment.id)[:8]
    user_short = str(instance.user.id)[:8]
    submission_short = str(instance.id)[:8]

    # Ограничиваем длину имени файла
    if len(filename) > 100:
        name, ext = filename.rsplit(".", 1) if "." in filename else (filename, "")
        filename = name[:90] + "." + ext if ext else name[:100]

    return f"sub/{assignment_short}/{user_short}/{submission_short}/{filename}"


class SubmissionStatus(models.TextChoices):
    DRAFT = ("draft", "Черновик")
    SUBMITTED = ("submitted", "Отправлено")
    UNDER_REVIEW = ("under_review", "На проверке")
    APPROVED = ("approved", "Одобрено")
    REJECTED = ("rejected", "Отклонено")
    NEEDS_REVISION = ("needs_revision", "Требует доработки")


class AssignmentSubmission(BaseModel):
    assignment = models.ForeignKey(
        Assignment, on_delete=models.CASCADE, related_name="submissions", verbose_name="Задание"
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="assignment_submissions", verbose_name="Студент"
    )
    content = models.TextField(blank=True, verbose_name="Текстовый ответ")
    file = models.FileField(
        upload_to=submission_file_path,
        blank=True,
        null=True,
        verbose_name="Файл с решением",
        max_length=255,
        help_text="Максимальный размер файла: 1 МБ",
    )
    status = models.CharField(
        max_length=20, choices=SubmissionStatus.choices, default=SubmissionStatus.DRAFT, verbose_name="Статус"
    )
    submitted_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата отправки")
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name="Оценка")
    feedback = models.TextField(blank=True, verbose_name="Комментарий преподавателя")
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_submissions",
        verbose_name="Проверил",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата проверки")
    resubmission_count = models.PositiveIntegerField(default=0, verbose_name="Количество пересдач")

    class Meta:
        verbose_name = "Assignment Submission"
        verbose_name_plural = "Assignment Submissions"
        unique_together = [("assignment", "user")]
        ordering = ("-submitted_at", "-created_at")

    def clean(self) -> None:
        super().clean()
        # Для черновиков разрешаем пустое содержание, для остальных статусов требуется content или file
        if self.status != SubmissionStatus.DRAFT and not self.content and (not self.file):
            raise ValidationError("Необходимо указать либо текстовый ответ, либо загрузить файл")
        if self.score is not None:
            if self.score < 0 or self.score > self.assignment.max_points:
                raise ValidationError(f"Оценка должна быть в диапазоне от 0 до {self.assignment.max_points}")
        if self.status in (SubmissionStatus.APPROVED, SubmissionStatus.REJECTED) and (not self.reviewed_by):
            raise ValidationError("Для финальных статусов необходимо указать проверяющего")

    def save(self, *args, **kwargs) -> None:
        if self.status in (SubmissionStatus.SUBMITTED, SubmissionStatus.UNDER_REVIEW) and (not self.submitted_at):
            self.submitted_at = timezone.now()
        if self.status in (SubmissionStatus.APPROVED, SubmissionStatus.REJECTED, SubmissionStatus.NEEDS_REVISION):
            if not self.reviewed_at:
                self.reviewed_at = timezone.now()
        super().save(*args, **kwargs)

    @property
    def is_deadline_passed(self) -> bool:
        if not self.assignment.due_at:
            return False
        return timezone.now() > self.assignment.due_at

    @property
    def can_resubmit(self) -> bool:
        if self.status == SubmissionStatus.DRAFT:
            return True
        if self.status == SubmissionStatus.NEEDS_REVISION:
            return True
        if self.status == SubmissionStatus.REJECTED:
            return True
        return False

    def submit(self) -> None:
        if self.is_deadline_passed:
            raise ValidationError("Дедлайн сдачи задания истёк")
        if not self.content and (not self.file):
            raise ValidationError("Необходимо указать либо текстовый ответ, либо загрузить файл")
        self.status = SubmissionStatus.UNDER_REVIEW
        self.submitted_at = timezone.now()
        self.save()

    def resubmit(self) -> None:
        if not self.can_resubmit:
            raise ValidationError("Пересдача недоступна для текущего статуса")
        if self.is_deadline_passed:
            raise ValidationError("Дедлайн сдачи задания истёк")
        self.status = SubmissionStatus.UNDER_REVIEW
        self.submitted_at = timezone.now()
        self.resubmission_count += 1
        self.reviewed_by = None
        self.reviewed_at = None
        self.feedback = ""
        self.score = None
        self.save()

    def __str__(self) -> str:
        return f"{self.user.username} - {self.assignment.title} ({self.get_status_display()})"  # type: ignore[attr-defined]
