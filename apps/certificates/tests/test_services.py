import pytest

from apps.certificates.services import CertificateService


@pytest.mark.django_db
def test_create_certificate(completed_enrollment):
    certificate = CertificateService.create_certificate(completed_enrollment.id)
    assert certificate.pk is not None
    assert certificate.enrollment == completed_enrollment


@pytest.mark.django_db
def test_cannot_create_certificate_for_active_enrollment(active_enrollment):
    with pytest.raises(Exception):  # ValidationError или ValueError
        CertificateService.create_certificate(active_enrollment.id)


@pytest.mark.django_db
def test_generate_pdf(certificate):
    pdf_buffer = CertificateService.generate_pdf(certificate)
    assert pdf_buffer is not None
    assert len(pdf_buffer.getvalue()) > 0


@pytest.mark.django_db
def test_get_certificate_by_number(certificate):
    found = CertificateService.get_certificate(certificate.certificate_number)
    assert found is not None
    assert found.id == certificate.id


@pytest.mark.django_db
def test_get_certificate_not_found():
    found = CertificateService.get_certificate("NONEXISTENT")
    assert found is None
