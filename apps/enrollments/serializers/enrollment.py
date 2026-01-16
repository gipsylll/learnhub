from typing import Any

from apps.enrollments.models import CourseEnrollment


def serialize_enrollment(enrollment: CourseEnrollment) -> dict[str, Any]:
    return {
        "id": str(enrollment.id),
        "user_id": str(enrollment.user.id),
        "course_id": str(enrollment.course.id),
        "course": {
            "id": str(enrollment.course.id),
            "title": enrollment.course.title,
        },
        "status": enrollment.status,
        "status_display": enrollment.get_status_display(),  # type: ignore[attr-defined]
        "enrolled_at": enrollment.enrolled_at.isoformat(),
        "completed_at": enrollment.completed_at.isoformat() if enrollment.completed_at else None,
        "final_grade": float(enrollment.final_grade) if enrollment.final_grade else None,
    }


def serialize_enrollment_detail(enrollment: CourseEnrollment) -> dict[str, Any]:
    data = serialize_enrollment(enrollment)
    data.update({
        "user": {"id": str(enrollment.user.id), "username": enrollment.user.username, "email": enrollment.user.email},
        "course": {
            "id": str(enrollment.course.id),
            "title": enrollment.course.title,
            "description": enrollment.course.description,
        },
    })
    return data
