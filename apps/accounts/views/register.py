from django.contrib.auth import login
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.serializers import RegisterSerializer, UserSerializer
from apps.core.csrf import CsrfExemptSessionAuthentication


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = [CsrfExemptSessionAuthentication]

    @extend_schema(
        request=RegisterSerializer,
        responses={
            201: UserSerializer,
            400: OpenApiResponse(
                description="Ошибка валидации данных или пользователь с таким username/email уже существует"
            ),
            500: OpenApiResponse(description="Внутренняя ошибка сервера"),
        },
        summary="Регистрация нового пользователя",
        description="Создаёт нового пользователя с указанной ролью (student, instructor, reviewer, admin)",
    )
    def post(self, request: Request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = serializer.save()
            user.refresh_from_db()
            login(request, user)
            return Response({"user": UserSerializer(user).data}, status=status.HTTP_201_CREATED)
        except IntegrityError as e:
            error_message = str(e).lower()
            if "username" in error_message or "unique constraint" in error_message:
                raise ValidationError({"username": ["Пользователь с таким именем уже зарегистрирован"]})
            if "email" in error_message:
                raise ValidationError({"email": ["Пользователь с таким email уже зарегистрирован"]})
            raise ValidationError({"detail": "Ошибка при создании пользователя"})
        except DjangoValidationError as e:
            raise ValidationError(e.message_dict if hasattr(e, "message_dict") else str(e))
        except Exception as e:
            raise APIException(f"Ошибка при регистрации: {e!s}")
