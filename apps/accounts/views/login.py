from django.contrib.auth import login
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import permissions
from rest_framework.exceptions import APIException
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.serializers import LoginSerializer, UserSerializer
from apps.core.csrf import CsrfExemptSessionAuthentication


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = [CsrfExemptSessionAuthentication]

    @extend_schema(
        request=LoginSerializer,
        responses={
            200: UserSerializer,
            400: OpenApiResponse(description="Ошибка валидации данных"),
            401: OpenApiResponse(description="Неверные учетные данные или учетная запись отключена"),
            500: OpenApiResponse(description="Внутренняя ошибка сервера"),
        },
        summary="Вход в систему",
        description="Аутентифицирует пользователя по username и password, создаёт сессию",
    )
    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        try:
            login(request, user)
            user.refresh_from_db()
            return Response({"user": UserSerializer(user).data})
        except Exception as e:
            raise APIException(f"Ошибка при входе в систему: {e!s}")
