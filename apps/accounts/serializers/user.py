from rest_framework import serializers

from apps.accounts.models import User, UserProfile


class UserProfileSerializer(serializers.ModelSerializer[UserProfile]):
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = ("display_name", "bio", "timezone", "language", "avatar", "avatar_url")

    def get_avatar_url(self, obj):
        if obj.avatar:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.avatar.url)
            return obj.avatar.url
        return None


class UserSerializer(serializers.ModelSerializer[User]):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "role",
            "first_name",
            "last_name",
            "avatar_s3_bucket",
            "avatar_s3_object_key",
            "profile",
        )
