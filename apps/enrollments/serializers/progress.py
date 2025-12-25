from apps.enrollments.models import LessonProgress


def serialize_lesson_progress(progress: LessonProgress) -> dict:
    return {
        "id": str(progress.id),
        "enrollment_id": str(progress.enrollment.id),
        "lesson_id": str(progress.lesson.id),
        "lesson_title": progress.lesson.title,
        "status": progress.status,
        "status_display": progress.get_status_display(),
        "progress_percentage": progress.progress_percentage,
        "started_at": progress.started_at.isoformat() if progress.started_at else None,
        "completed_at": progress.completed_at.isoformat() if progress.completed_at else None,
    }
