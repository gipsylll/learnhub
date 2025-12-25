from django.contrib import admin, messages

from apps.certificates.models import Certificate
from apps.certificates.services import CertificateService


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("certificate_number", "enrollment", "issued_at", "has_pdf")
    list_filter = ("issued_at",)
    search_fields = ("certificate_number", "enrollment__user__username", "enrollment__course__title")
    readonly_fields = ("certificate_number", "issued_at", "created_at", "updated_at")
    fieldsets = (
        ("Основная информация", {"fields": ("enrollment", "certificate_number")}),
        ("Файл", {"fields": ("pdf_file",)}),
        ("Метаданные", {"fields": ("issued_at", "created_at", "updated_at")}),
    )
    actions = ["generate_pdf_action"]

    def has_pdf(self, obj):
        return bool(obj.pdf_file)

    has_pdf.boolean = True
    has_pdf.short_description = "PDF файл"

    def generate_pdf_action(self, request, queryset):
        """Генерирует PDF для выбранных сертификатов."""
        count = 0
        for certificate in queryset:
            try:
                if not certificate.pdf_file:
                    CertificateService.save_pdf_to_certificate(certificate)
                    count += 1
            except Exception as e:
                self.message_user(
                    request,
                    f"Ошибка генерации PDF для {certificate.certificate_number}: {e!s}",
                    level=messages.ERROR,
                )
        if count > 0:
            self.message_user(request, f"PDF сгенерирован для {count} сертификат(ов).", level=messages.SUCCESS)

    generate_pdf_action.short_description = "Сгенерировать PDF для выбранных сертификатов"
