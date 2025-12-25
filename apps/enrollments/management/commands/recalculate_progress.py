from django.core.management.base import BaseCommand
from django.db import transaction

from apps.enrollments.models import CourseEnrollment, EnrollmentStatus, LessonProgress, LessonProgressStatus
from apps.enrollments.services.enrollment import EnrollmentService
from apps.enrollments.services.progress import ProgressService


class Command(BaseCommand):
    help = "Пересчитывает прогресс всех активных записей на курсы"

    def add_arguments(self, parser) -> None:
        parser.add_argument("--enrollment-id", type=str, help="ID конкретной записи для пересчета (опционально)")
        parser.add_argument(
            "--dry-run", action="store_true", help="Показать что будет сделано без сохранения изменений"
        )

    def handle(self, *args, **options) -> None:
        enrollment_id = options.get("enrollment_id")
        dry_run = options.get("dry_run", False)
        enrollment_service = EnrollmentService()
        progress_service = ProgressService()
        if enrollment_id:
            enrollments = CourseEnrollment.objects.filter(id=enrollment_id, status=EnrollmentStatus.ACTIVE)
        else:
            enrollments = CourseEnrollment.objects.filter(status=EnrollmentStatus.ACTIVE)
        total = enrollments.count()
        self.stdout.write(f"Найдено активных записей: {total}")
        updated_count = 0
        completed_count = 0
        for enrollment in enrollments.select_related("course", "user"):
            try:
                with transaction.atomic():
                    self._recalculate_enrollment_progress(enrollment, enrollment_service, progress_service)
                    if not dry_run:
                        enrollment.save()
                        updated_count += 1
                        if enrollment.status == EnrollmentStatus.COMPLETED:
                            completed_count += 1
                    else:
                        self.stdout.write(
                            f"[DRY RUN] Обновлена запись {enrollment.id} ({enrollment.user.username} - {enrollment.course.title})"
                        )
            except Exception as e:
                self.stderr.write(f"Ошибка при пересчете записи {enrollment.id}: {e}")
        if not dry_run:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Пересчет завершен. Обновлено записей: {updated_count}, завершено курсов: {completed_count}"
                )
            )
        else:
            self.stdout.write(self.style.WARNING("Режим dry-run: изменения не были сохранены"))

    def _recalculate_enrollment_progress(
        self, enrollment: CourseEnrollment, enrollment_service: EnrollmentService, progress_service: ProgressService
    ) -> None:
        progresses = LessonProgress.objects.filter(enrollment=enrollment).select_related("lesson")
        mandatory_lessons = enrollment.course.modules.prefetch_related("lessons").values_list("lessons", flat=True)
        from apps.catalog.models import Lesson

        mandatory_lesson_ids = set(
            Lesson.objects.filter(id__in=mandatory_lessons, is_mandatory=True).values_list("id", flat=True)
        )
        completed_progresses = progresses.filter(
            lesson_id__in=mandatory_lesson_ids, status=LessonProgressStatus.COMPLETED
        ).count()
        if (
            completed_progresses == len(mandatory_lesson_ids)
            and len(mandatory_lesson_ids) > 0
            and (enrollment.status == EnrollmentStatus.ACTIVE)
        ):
            final_grade = enrollment_service.calculate_final_grade(enrollment)
            enrollment_service.update_enrollment_status(enrollment, EnrollmentStatus.COMPLETED, final_grade=final_grade)
