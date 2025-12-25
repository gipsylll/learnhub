from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import permissions
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserProfile
from apps.accounts.serializers import ProfileUpdateSerializer, UserSerializer


@method_decorator(csrf_exempt, name="dispatch")
class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        responses={
            200: UserSerializer,
            401: OpenApiResponse(description="Пользователь не аутентифицирован"),
            500: OpenApiResponse(description="Внутренняя ошибка сервера"),
        },
        summary="Получить профиль пользователя",
        description="Возвращает информацию о текущем аутентифицированном пользователе и его профиле",
    )
    def get(self, request: Request) -> Response:
        try:
            request.user.refresh_from_db()
            UserProfile.objects.get_or_create(user=request.user)
            return Response({"user": UserSerializer(request.user, context={"request": request}).data})
        except Exception as e:
            raise APIException(f"Ошибка при получении профиля: {e!s}")

    @extend_schema(
        request=ProfileUpdateSerializer,
        responses={
            200: UserSerializer,
            400: OpenApiResponse(description="Ошибка валидации данных"),
            401: OpenApiResponse(description="Пользователь не аутентифицирован"),
            500: OpenApiResponse(description="Внутренняя ошибка сервера"),
        },
        summary="Обновить профиль пользователя",
        description="Частично обновляет профиль пользователя (display_name, bio, timezone, language, avatar)",
    )
    def patch(self, request: Request) -> Response:
        try:
            profile, _ = UserProfile.objects.get_or_create(user=request.user)
            serializer = ProfileUpdateSerializer(profile, data=request.data, partial=True, context={"request": request})
            serializer.is_valid(raise_exception=True)
            serializer.save()
            request.user.refresh_from_db()
            return Response({"user": UserSerializer(request.user, context={"request": request}).data})
        except IntegrityError as e:
            error_message = str(e).lower()
            raise ValidationError({"detail": f"Ошибка целостности данных при обновлении профиля: {error_message}"})
        except DjangoValidationError as e:
            raise ValidationError(e.message_dict if hasattr(e, "message_dict") else str(e))
        except Exception as e:
            raise APIException(f"Ошибка при обновлении профиля: {e!s}")
