import logging

from django.conf import settings
from django.core.mail import send_mail

from apps.enrollments.models import CourseEnrollment, EnrollmentStatus

logger = logging.getLogger(__name__)


class NotificationService:
    def send_enrollment_status_notification(
        self, enrollment: CourseEnrollment, old_status: EnrollmentStatus | None, new_status: EnrollmentStatus
    ) -> None:
        if old_status == new_status:
            return
        try:
            self._send_email_notification(enrollment, old_status, new_status)
        except Exception as e:
            logger.error(f"Ошибка отправки email уведомления для enrollment {enrollment.id}: {e}", exc_info=True)
        try:
            self._send_webhook_notification(enrollment, old_status, new_status)
        except Exception as e:
            logger.error(f"Ошибка отправки webhook уведомления для enrollment {enrollment.id}: {e}", exc_info=True)

    def _send_email_notification(
        self, enrollment: CourseEnrollment, old_status: EnrollmentStatus | None, new_status: EnrollmentStatus
    ) -> None:
        user = enrollment.user
        course = enrollment.course
        status_messages = {
            EnrollmentStatus.ACTIVE: "Вы успешно записались на курс",
            EnrollmentStatus.COMPLETED: "Поздравляем! Вы завершили курс",
            EnrollmentStatus.DROPPED: "Ваша запись на курс была прервана",
            EnrollmentStatus.FAILED: "К сожалению, вы не прошли курс",
        }
        subject = f"Изменение статуса курса: {course.title}"
        message = f"\nЗдравствуйте, {user.username}!\n\n{status_messages.get(new_status, f'Статус вашей записи на курс изменен на: {new_status}')}\n\nКурс: {course.title}\nСтатус: {enrollment.get_status_display()}\n"  # type: ignore[attr-defined]
        if new_status == EnrollmentStatus.COMPLETED and enrollment.final_grade:
            message += f"Финальная оценка: {enrollment.final_grade}\n"
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@example.com"),
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception as e:
            logger.warning(f"Не удалось отправить email на {user.email}: {e}")

    def _send_webhook_notification(
        self, enrollment: CourseEnrollment, old_status: EnrollmentStatus | None, new_status: EnrollmentStatus
    ) -> None:
        webhook_url = getattr(settings, "ENROLLMENT_WEBHOOK_URL", None)
        if not webhook_url:
            return
        try:
            import requests  # type: ignore[import-untyped]
        except ImportError:
            logger.warning("Библиотека requests не установлена. Webhook уведомления недоступны.")
            return
        payload = {
            "enrollment_id": str(enrollment.id),
            "user_id": str(enrollment.user.id),
            "course_id": str(enrollment.course.id),
            "old_status": old_status.value if old_status else None,
            "new_status": new_status.value,
            "final_grade": float(enrollment.final_grade) if enrollment.final_grade else None,
        }
        try:
            response = requests.post(webhook_url, json=payload, timeout=5)
            response.raise_for_status()
        except requests.RequestException as e:
            logger.warning(f"Не удалось отправить webhook на {webhook_url}: {e}")
