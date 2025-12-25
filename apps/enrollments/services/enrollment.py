from decimal import Decimal
from uuid import UUID

from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.catalog.models import Course
from apps.catalog.services.prerequisites import check_course_prerequisites, get_required_courses
from apps.enrollments.models import CourseEnrollment, EnrollmentStatus, LessonProgress
from apps.enrollments.signals import enrollment_status_changed


class EnrollmentService:
    def enroll_user(self, user: User, course: Course) -> CourseEnrollment:
        if not course.is_published:
            raise ValueError("Нельзя записаться на неопубликованный курс")
        if CourseEnrollment.objects.filter(user=user, course=course).exists():
            raise ValueError("Пользователь уже записан на этот курс")
        required_courses = get_required_courses(course)
        if required_courses:
            user_completed_course_ids = set(
                CourseEnrollment.objects.filter(user=user, status=EnrollmentStatus.COMPLETED).values_list(
                    "course_id", flat=True
                )
            )
            user_completed_courses = {c for c in required_courses if c.id in user_completed_course_ids}
            can_enroll, missing = check_course_prerequisites(course, user_completed_courses)
            if not can_enroll:
                missing_titles = ", ".join(missing)
                raise ValueError(f"Не выполнены prerequisites курса. Требуются курсы: {missing_titles}")
        with transaction.atomic():
            enrollment = CourseEnrollment.objects.create(user=user, course=course, status=EnrollmentStatus.ACTIVE)
            self._create_lesson_progresses(enrollment)
            enrollment_status_changed.send(
                sender=CourseEnrollment, instance=enrollment, old_status=None, new_status=EnrollmentStatus.ACTIVE
            )
        return enrollment

    def _create_lesson_progresses(self, enrollment: CourseEnrollment) -> None:
        from apps.catalog.models import Lesson

        lessons_qs = Lesson.objects.filter(module__course=enrollment.course).order_by(
            "module__order_number", "order_number"
        )
        LessonProgress.objects.bulk_create([
            LessonProgress(enrollment=enrollment, lesson=lesson, status="not_started", progress_percentage=0)
            for lesson in lessons_qs
        ])

    def update_enrollment_status(
        self, enrollment: CourseEnrollment, new_status: EnrollmentStatus, final_grade: Decimal | None = None
    ) -> CourseEnrollment:
        old_status = enrollment.status
        if old_status == new_status:
            return enrollment
        if new_status == EnrollmentStatus.COMPLETED:
            enrollment.completed_at = timezone.now()
            if final_grade is not None:
                enrollment.final_grade = final_grade
        enrollment.status = new_status
        enrollment.full_clean()
        enrollment.save()
        enrollment_status_changed.send(
            sender=CourseEnrollment, instance=enrollment, old_status=old_status, new_status=new_status
        )
        return enrollment

    def get_user_enrollments(self, user: User, status: EnrollmentStatus | None = None) -> list[CourseEnrollment]:
        queryset = CourseEnrollment.objects.filter(user=user).select_related("course", "course__instructor")
        if status:
            queryset = queryset.filter(status=status)
        return list(queryset)

    def get_course_enrollments(self, course: Course, status: EnrollmentStatus | None = None) -> list[CourseEnrollment]:
        queryset = CourseEnrollment.objects.filter(course=course).select_related("user")
        if status:
            queryset = queryset.filter(status=status)
        return list(queryset)

    def get_enrollment(self, enrollment_id: UUID) -> CourseEnrollment | None:
        return CourseEnrollment.objects.filter(id=enrollment_id).select_related("user", "course").first()

    def calculate_final_grade(self, enrollment: CourseEnrollment) -> Decimal:
        progresses = LessonProgress.objects.filter(enrollment=enrollment, lesson__is_mandatory=True).select_related(
            "lesson"
        )
        if not progresses.exists():
            return Decimal(0)
        total_weight = sum(progress.lesson.duration_minutes for progress in progresses)
        if total_weight == 0:
            return Decimal(0)
        weighted_sum = sum(progress.progress_percentage * progress.lesson.duration_minutes for progress in progresses)
        return Decimal(str(round(weighted_sum / total_weight, 2)))
