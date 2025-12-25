from django.http import FileResponse, Http404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import UserRole
from apps.certificates.models import Certificate
from apps.certificates.serializers import CertificateSerializer
from apps.certificates.services import CertificateService
from apps.enrollments.models import CourseEnrollment, EnrollmentStatus


class CertificateViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CertificateSerializer
    permission_classes = [IsAuthenticated]
    service = CertificateService()

    def get_queryset(self):  # type: ignore[override]
        user = self.request.user
        return Certificate.objects.filter(enrollment__user=user)

    @action(detail=False, methods=["get"])
    def by_number(self, request):
        """Получает сертификат по номеру (только свой)."""
        certificate_number = request.query_params.get("number")
        if not certificate_number:
            return Response({"detail": "Необходимо указать номер сертификата"}, status=status.HTTP_400_BAD_REQUEST)
        certificate = self.service.get_certificate(certificate_number)
        if not certificate:
            return Response({"detail": "Сертификат не найден"}, status=status.HTTP_404_NOT_FOUND)
        if certificate.enrollment.user != request.user:
            return Response({"detail": "Доступ запрещён"}, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(certificate)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def upload_pdf(self, request, pk=None):
        """Загружает PDF файл для сертификата (генерируется на фронтенде)."""
        certificate = self.get_object()

        # Проверяем права доступа
        if certificate.enrollment.user != request.user:
            return Response({"detail": "Доступ запрещён"}, status=status.HTTP_403_FORBIDDEN)

        if certificate.pdf_file:
            return Response({"detail": "PDF уже загружен"}, status=status.HTTP_400_BAD_REQUEST)

        if "pdf_file" not in request.FILES:
            return Response({"detail": "Необходимо загрузить PDF файл"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            pdf_file = request.FILES["pdf_file"]
            # Проверяем, что это PDF файл
            if not pdf_file.name.lower().endswith(".pdf"):
                return Response({"detail": "Файл должен быть в формате PDF"}, status=status.HTTP_400_BAD_REQUEST)

            filename = f"{certificate.certificate_number}.pdf"
            certificate.pdf_file.save(filename, pdf_file, save=True)
            serializer = self.get_serializer(certificate)
            return Response(serializer.data)
        except Exception as e:
            return Response({"detail": f"Ошибка загрузки PDF: {e!s}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated])
    def issue(self, request):
        """Выдаёт сертификат для завершённого курса (студенты могут выдавать себе, если курс завершен)."""
        enrollment_id = request.data.get("enrollment_id")
        if not enrollment_id:
            return Response({"detail": "Необходимо указать enrollment_id"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            enrollment = CourseEnrollment.objects.get(id=enrollment_id)

            # Проверяем права доступа: студенты могут выдавать только себе
            if request.user.role == UserRole.STUDENT and enrollment.user != request.user:
                return Response(
                    {"detail": "Вы можете выдавать сертификаты только для своих курсов"},
                    status=status.HTTP_403_FORBIDDEN,
                )

            # Проверяем, что курс завершен
            if enrollment.status != EnrollmentStatus.COMPLETED:
                return Response(
                    {"detail": "Сертификат можно выдать только для завершённого курса"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Создаем сертификат без генерации PDF (PDF генерируется на фронтенде)
            certificate = self.service.create_certificate(enrollment_id)
            serializer = self.get_serializer(certificate)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except CourseEnrollment.DoesNotExist:
            return Response({"detail": "Запись на курс не найдена"}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["get"])
    def download_pdf(self, request, pk=None):
        """Скачивание PDF сертификата (только своего)."""
        try:
            certificate = self.get_object()
        except Http404:
            return Response({"detail": "Сертификат не найден"}, status=status.HTTP_404_NOT_FOUND)

        # Дополнительная проверка прав (queryset уже отфильтрован, но на всякий случай)
        if certificate.enrollment.user != request.user:
            return Response({"detail": "Доступ запрещён"}, status=status.HTTP_403_FORBIDDEN)

        if not certificate.pdf_file:
            return Response({"detail": "PDF файл не сгенерирован"}, status=status.HTTP_404_NOT_FOUND)

        try:
            if not certificate.pdf_file.storage.exists(certificate.pdf_file.name):
                return Response({"detail": "PDF файл не найден на сервере"}, status=status.HTTP_404_NOT_FOUND)
            file = certificate.pdf_file.open()
            response = FileResponse(file, content_type="application/pdf")
            response["Content-Disposition"] = f'attachment; filename="{certificate.certificate_number}.pdf"'
            return response
        except FileNotFoundError as e:
            return Response({"detail": f"PDF файл не найден: {e!s}"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response(
                {"detail": f"Ошибка при открытии файла: {e!s}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CertificateVerifyView(viewsets.GenericViewSet):
    """Публичный API для проверки сертификата по номеру."""

    permission_classes = []  # Публичный доступ

    @action(detail=False, methods=["get"])
    def verify(self, request):
        """Проверяет сертификат по номеру."""
        certificate_number = request.query_params.get("number")
        if not certificate_number:
            return Response({"detail": "Необходимо указать номер сертификата"}, status=status.HTTP_400_BAD_REQUEST)
        certificate = CertificateService.get_certificate(certificate_number)
        if not certificate:
            return Response({"valid": False, "detail": "Сертификат не найден"}, status=status.HTTP_404_NOT_FOUND)
        serializer = CertificateSerializer(certificate, context={"request": request})
        return Response({"valid": True, "certificate": serializer.data})
