from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.accounts.models import User, UserProfile


@receiver(post_save, sender=User)
def ensure_user_profile(sender: type["User"], instance: User, created: bool, **kwargs: object) -> None:
    del sender, kwargs
    if not created:
        return
    UserProfile.objects.get_or_create(user=instance)
