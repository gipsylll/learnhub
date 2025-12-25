from rest_framework import serializers

from apps.accounts.models import UserProfile


class ProfileUpdateSerializer(serializers.ModelSerializer[UserProfile]):
    class Meta:
        model = UserProfile
        fields = ("display_name", "bio", "timezone", "language", "avatar")
        extra_kwargs = {field: {"required": False} for field in fields}
