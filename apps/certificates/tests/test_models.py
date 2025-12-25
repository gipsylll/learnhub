import pytest

from apps.certificates.models import Certificate


@pytest.mark.django_db
def test_certificate_create(completed_enrollment):
    certificate = Certificate.objects.create(enrollment=completed_enrollment)
    assert certificate.pk is not None
    assert certificate.certificate_number is not None
    assert len(certificate.certificate_number) > 0


@pytest.mark.django_db
def test_certificate_number_unique(completed_enrollment):
    cert1 = Certificate.objects.create(enrollment=completed_enrollment)
    # Создаём другое enrollment для второго сертификата
    from apps.enrollments.models import CourseEnrollment

    enrollment2 = CourseEnrollment.objects.create(
        user=completed_enrollment.user,
        course=completed_enrollment.course,
        status="completed",
        final_grade=85.0,
    )
    cert2 = Certificate.objects.create(enrollment=enrollment2)
    assert cert1.certificate_number != cert2.certificate_number
