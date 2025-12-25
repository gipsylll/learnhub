from django_filters import rest_framework as filters

from apps.assignments.models import Assignment


class AssignmentFilter(filters.FilterSet):
    is_required = filters.BooleanFilter()
    due_at = filters.DateFromToRangeFilter()
    lesson = filters.UUIDFilter(field_name="lesson_id")

    class Meta:
        model = Assignment
        fields = ["is_required", "due_at", "lesson"]
