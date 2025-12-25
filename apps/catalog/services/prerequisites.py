from django.core.exceptions import ValidationError

from apps.catalog.models import Course


def get_required_courses(course: Course) -> set[Course]:
    return {prereq.required_course for prereq in course.prerequisites.all()}


def check_circular_dependencies(course: Course, required_course: Course) -> None:
    if required_course.prerequisites.filter(required_course=course).exists():
        raise ValidationError(
            f"Циклическая зависимость: курс '{required_course.title}' уже требует курс '{course.title}'."
        )
    visited: set[Course] = set()
    to_check = [required_course]
    while to_check:
        current = to_check.pop()
        if current == course:
            raise ValidationError(
                f"Циклическая зависимость: курс '{required_course.title}' требует курс '{course.title}' через цепочку других курсов."
            )
        if current in visited:
            continue
        visited.add(current)
        for prereq in current.prerequisites.all():
            to_check.append(prereq.required_course)


def check_course_prerequisites(course: Course, user_completed_courses: set[Course]) -> tuple[bool, list[str]]:
    required = get_required_courses(course)
    missing = [c.title for c in required if c not in user_completed_courses]
    return (len(missing) == 0, missing)
