from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.submissions.models import AssignmentSubmission, SubmissionStatus


@pytest.mark.django_db
def test_submission_create(assignment, student_user):
    submission = AssignmentSubmission.objects.create(assignment=assignment, user=student_user, content="Test answer")
    assert submission.pk is not None
    assert submission.status == SubmissionStatus.DRAFT


@pytest.mark.django_db
def test_submission_requires_content_or_file(assignment, student_user):
    with pytest.raises(ValidationError):
        submission = AssignmentSubmission(assignment=assignment, user=student_user)
        submission.full_clean()


@pytest.mark.django_db
def test_submission_submit(assignment, student_user):
    assignment.due_at = timezone.now() + timedelta(days=1)
    assignment.save()
    submission = AssignmentSubmission.objects.create(assignment=assignment, user=student_user, content="Test answer")
    submission.submit()
    assert submission.status == SubmissionStatus.SUBMITTED
    assert submission.submitted_at is not None


@pytest.mark.django_db
def test_submission_cannot_submit_after_deadline(assignment, student_user):
    assignment.due_at = timezone.now() - timedelta(days=1)
    assignment.save()
    submission = AssignmentSubmission.objects.create(assignment=assignment, user=student_user, content="Test answer")
    with pytest.raises(ValidationError):
        submission.submit()


@pytest.mark.django_db
def test_submission_resubmit(assignment, student_user):
    assignment.due_at = timezone.now() + timedelta(days=1)
    assignment.save()
    submission = AssignmentSubmission.objects.create(
        assignment=assignment, user=student_user, content="Test answer", status=SubmissionStatus.REJECTED
    )
    submission.resubmit()
    assert submission.status == SubmissionStatus.SUBMITTED
    assert submission.resubmission_count == 1
