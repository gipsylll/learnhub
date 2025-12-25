from rest_framework import serializers

from apps.certificates.models import Certificate


class CertificateSerializer(serializers.ModelSerializer[Certificate]):
    user_username = serializers.CharField(source="enrollment.user.username", read_only=True)
    course_title = serializers.CharField(source="enrollment.course.title", read_only=True)
    pdf_url = serializers.SerializerMethodField()

    class Meta:
        model = Certificate
        fields = [
            "id",
            "certificate_number",
            "enrollment",
            "user_username",
            "course_title",
            "pdf_file",
            "pdf_url",
            "issued_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ("id", "certificate_number", "issued_at", "created_at", "updated_at")

    def get_pdf_url(self, obj):
        if obj.pdf_file:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.pdf_file.url)
            return obj.pdf_file.url
        return None
