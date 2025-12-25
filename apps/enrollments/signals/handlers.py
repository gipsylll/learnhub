from django.dispatch import receiver

from apps.enrollments.signals import enrollment_status_changed


@receiver(enrollment_status_changed)
def send_enrollment_notification(sender, instance, old_status, new_status, **kwargs) -> None:
    from apps.enrollments.services.notifications import NotificationService

    notification_service = NotificationService()
    notification_service.send_enrollment_status_notification(
        enrollment=instance, old_status=old_status, new_status=new_status
    )
