from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.accounts.models import User, UserRole
from apps.assignments.models import Assignment
from apps.submissions.models import AssignmentSubmission, SubmissionStatus


class SubmissionService:
    @staticmethod
    def create_submission(assignment_id: UUID, user: User, content: str = "", file=None) -> AssignmentSubmission:
        assignment = Assignment.objects.get(id=assignment_id)
        existing = AssignmentSubmission.objects.filter(assignment=assignment, user=user).first()
        if existing:
            raise ValidationError("Submission для этого задания уже существует. Используйте обновление или пересдачу.")
        submission = AssignmentSubmission.objects.create(
            assignment=assignment, user=user, content=content, file=file, status=SubmissionStatus.DRAFT
        )
        return submission

    @staticmethod
    def get_submission(submission_id: UUID) -> AssignmentSubmission:
        try:
            return AssignmentSubmission.objects.get(id=submission_id)
        except AssignmentSubmission.DoesNotExist:
            raise ValueError("Submission не найдена")

    @staticmethod
    def get_user_submission(assignment_id: UUID, user: User) -> AssignmentSubmission | None:
        return AssignmentSubmission.objects.filter(assignment_id=assignment_id, user=user).first()

    @staticmethod
    def update_submission(
        submission_id: UUID, user: User, content: str | None = None, file=None
    ) -> AssignmentSubmission:
        submission = SubmissionService.get_submission(submission_id)
        if submission.user != user:
            raise ValidationError("Вы можете обновлять только свои submissions")
        if submission.status != SubmissionStatus.DRAFT:
            raise ValidationError("Можно обновлять только черновики")
        if content is not None:
            submission.content = content
        if file is not None:
            submission.file = file
        submission.full_clean()
        submission.save()
        return submission

    @staticmethod
    def submit_submission(submission_id: UUID, user: User) -> AssignmentSubmission:
        submission = SubmissionService.get_submission(submission_id)
        if submission.user != user:
            raise ValidationError("Вы можете отправлять только свои submissions")
        submission.submit()
        return submission

    @staticmethod
    def resubmit(submission_id: UUID, user: User, content: str | None = None, file=None) -> AssignmentSubmission:
        submission = SubmissionService.get_submission(submission_id)
        if submission.user != user:
            raise ValidationError("Вы можете пересдавать только свои submissions")
        if content is not None:
            submission.content = content
        if file is not None:
            submission.file = file
        submission.resubmit()
        return submission

    @staticmethod
    def _can_review_course(reviewer: User, course) -> bool:
        """Проверяет, может ли пользователь ревьюить задания курса."""
        # Администраторы могут ревьюить все
        if reviewer.role == UserRole.ADMIN:
            return True

        # Глобальные ревьюеры могут ревьюить все
        if reviewer.role == UserRole.REVIEWER:
            return True

        # Инструктор курса может ревьюить
        if reviewer.role == UserRole.INSTRUCTOR and course.instructor == reviewer:
            return True

        # Проверяем, есть ли у пользователя права ревьюера на этот курс
        from apps.catalog.models import CourseReviewer

        if CourseReviewer.objects.filter(course=course, reviewer=reviewer).exists():
            return True

        return False

    @staticmethod
    @transaction.atomic
    def review_submission(
        submission_id: UUID, reviewer: User, status: SubmissionStatus, score: float | None = None, feedback: str = ""
    ) -> AssignmentSubmission:
        if reviewer.role not in (UserRole.INSTRUCTOR, UserRole.REVIEWER, UserRole.ADMIN):
            raise ValidationError("Только преподаватели и ревьюеры могут проверять submissions")

        submission = SubmissionService.get_submission(submission_id)

        # Получаем курс через assignment -> lesson -> module -> course
        course = submission.assignment.lesson.module.course

        # Проверяем права на ревьюинг этого курса
        if not SubmissionService._can_review_course(reviewer, course):
            raise ValidationError("У вас нет прав на ревьюинг заданий этого курса")

        if submission.status != SubmissionStatus.SUBMITTED and submission.status != SubmissionStatus.UNDER_REVIEW:
            raise ValidationError("Можно проверять только отправленные submissions")
        submission.status = status
        submission.reviewed_by = reviewer
        submission.reviewed_at = None
        if score is not None:
            if score < 0 or score > submission.assignment.max_points:
                raise ValidationError(f"Оценка должна быть в диапазоне от 0 до {submission.assignment.max_points}")
            submission.score = score
        submission.feedback = feedback
        submission.full_clean()
        submission.save()
        return submission

    @staticmethod
    def get_submissions_by_assignment(assignment_id: UUID) -> list[AssignmentSubmission]:
        return list(AssignmentSubmission.objects.filter(assignment_id=assignment_id))

    @staticmethod
    def get_user_submissions(user: User) -> list[AssignmentSubmission]:
        return list(AssignmentSubmission.objects.filter(user=user))
