import secrets

from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import BaseModel
from apps.enrollments.models import CourseEnrollment, EnrollmentStatus


def certificate_pdf_path(instance: "Certificate", filename: str) -> str:
    """Генерирует путь для сохранения PDF сертификата."""
    return f"certificates/{instance.certificate_number}.pdf"


class Certificate(BaseModel):
    enrollment = models.OneToOneField(
        CourseEnrollment,
        on_delete=models.CASCADE,
        related_name="certificate",
        verbose_name="Зачисление на курс",
    )
    certificate_number = models.CharField(max_length=50, unique=True, db_index=True, verbose_name="Номер сертификата")
    pdf_file = models.FileField(
        upload_to=certificate_pdf_path, blank=True, null=True, verbose_name="PDF файл сертификата"
    )
    issued_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата выдачи")

    class Meta:
        verbose_name = "Certificate"
        verbose_name_plural = "Certificates"
        ordering = ("-issued_at",)

    def clean(self) -> None:
        super().clean()
        if self.enrollment.status != EnrollmentStatus.COMPLETED:
            raise ValidationError("Сертификат можно выдать только для завершённого курса")

    @staticmethod
    def generate_certificate_number() -> str:
        """Генерирует уникальный номер сертификата."""
        while True:
            number = f"CERT-{secrets.token_urlsafe(32).upper()[:16]}"
            if not Certificate.objects.filter(certificate_number=number).exists():
                return number

    def save(self, *args, **kwargs) -> None:
        if not self.certificate_number:
            self.certificate_number = self.generate_certificate_number()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.certificate_number} - {self.enrollment.user.username} - {self.enrollment.course.title}"
