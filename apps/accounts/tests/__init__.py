from apps.accounts.tests.test_models import UserManagerTests
from apps.accounts.tests.test_serializers import (
    LoginSerializerTests,
    ProfileUpdateSerializerTests,
    RegisterSerializerTests,
    UserSerializerTests,
)
from apps.accounts.tests.test_views import UserAPITests

__all__ = [
    "LoginSerializerTests",
    "ProfileUpdateSerializerTests",
    "RegisterSerializerTests",
    "UserAPITests",
    "UserManagerTests",
    "UserSerializerTests",
]
