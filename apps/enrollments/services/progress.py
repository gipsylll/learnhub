from uuid import UUID

from django.utils import timezone

from apps.enrollments.models import CourseEnrollment, LessonProgress, LessonProgressStatus
from apps.enrollments.services.enrollment import EnrollmentService


class ProgressService:
    def __init__(self) -> None:
        self.enrollment_service = EnrollmentService()

    def update_lesson_progress(
        self,
        enrollment: CourseEnrollment,
        lesson_id: UUID,
        progress_percentage: int,
        status: LessonProgressStatus | None = None,
    ) -> LessonProgress:
        if progress_percentage < 0 or progress_percentage > 100:
            raise ValueError("Процент выполнения должен быть от 0 до 100")
        progress = LessonProgress.objects.filter(enrollment=enrollment, lesson_id=lesson_id).first()
        if progress is None:
            # Создаем прогресс автоматически, если его нет
            progress = LessonProgress.objects.create(
                enrollment=enrollment,
                lesson_id=lesson_id,
                progress_percentage=0,
                status=LessonProgressStatus.NOT_STARTED,
            )
        old_status = progress.status
        progress.progress_percentage = progress_percentage
        if status:
            progress.status = status
            if status == LessonProgressStatus.IN_PROGRESS and (not progress.started_at):
                progress.started_at = timezone.now()
            if status == LessonProgressStatus.COMPLETED:
                progress.completed_at = timezone.now()
                progress.progress_percentage = 100
        elif progress_percentage == 100:
            progress.status = LessonProgressStatus.COMPLETED
            progress.completed_at = timezone.now()
        elif progress_percentage > 0 and progress.status == LessonProgressStatus.NOT_STARTED:
            progress.status = LessonProgressStatus.IN_PROGRESS
            progress.started_at = timezone.now()
        progress.full_clean()
        progress.save()
        if old_status != progress.status:
            self._check_enrollment_completion(enrollment)
        return progress

    def _check_enrollment_completion(self, enrollment: CourseEnrollment) -> None:
        from apps.enrollments.models import EnrollmentStatus, LessonProgressStatus

        mandatory_lessons = enrollment.course.modules.prefetch_related("lessons").values_list("lessons", flat=True)
        from apps.catalog.models import Lesson

        mandatory_lesson_ids = set(
            Lesson.objects.filter(id__in=mandatory_lessons, is_mandatory=True).values_list("id", flat=True)
        )
        completed_progresses = LessonProgress.objects.filter(
            enrollment=enrollment, lesson_id__in=mandatory_lesson_ids, status=LessonProgressStatus.COMPLETED
        ).count()
        if completed_progresses == len(mandatory_lesson_ids) and len(mandatory_lesson_ids) > 0:
            final_grade = self.enrollment_service.calculate_final_grade(enrollment)
            self.enrollment_service.update_enrollment_status(
                enrollment, EnrollmentStatus.COMPLETED, final_grade=final_grade
            )

    def get_enrollment_progress(self, enrollment: CourseEnrollment) -> dict[str, int]:
        progresses = LessonProgress.objects.filter(enrollment=enrollment).select_related("lesson", "lesson__module")
        total_lessons = progresses.count()
        if total_lessons == 0:
            return {"total": 0, "completed": 0, "in_progress": 0, "not_started": 0}
        completed = sum(1 for p in progresses if p.status == LessonProgressStatus.COMPLETED)
        in_progress = sum(1 for p in progresses if p.status == LessonProgressStatus.IN_PROGRESS)
        not_started = total_lessons - completed - in_progress
        return {"total": total_lessons, "completed": completed, "in_progress": in_progress, "not_started": not_started}
