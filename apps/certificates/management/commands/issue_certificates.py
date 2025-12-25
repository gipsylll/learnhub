from django.core.management.base import BaseCommand

from apps.certificates.services import CertificateService
from apps.enrollments.models import CourseEnrollment, EnrollmentStatus


class Command(BaseCommand):
    help = "Выдаёт сертификаты для всех завершённых курсов, у которых ещё нет сертификата"

    def handle(self, *args, **options):
        completed_enrollments = CourseEnrollment.objects.filter(status=EnrollmentStatus.COMPLETED).exclude(
            certificate__isnull=False
        )

        count = 0
        errors = 0

        for enrollment in completed_enrollments:
            try:
                CertificateService.issue_certificate(enrollment.id)
                count += 1
                self.stdout.write(
                    self.style.SUCCESS(f"Сертификат выдан для {enrollment.user.username} - {enrollment.course.title}")
                )
            except Exception as e:
                errors += 1
                self.stdout.write(self.style.ERROR(f"Ошибка при выдаче сертификата для {enrollment.id}: {e!s}"))

        self.stdout.write(self.style.SUCCESS(f"\nВыдано сертификатов: {count}, ошибок: {errors}"))
