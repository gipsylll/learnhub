from rest_framework import viewsets

from apps.assignments.filter import AssignmentFilter
from apps.assignments.models import Assignment
from apps.assignments.permissions import IsTeacherOrReadOnly
from apps.assignments.serializers import AssignmentSerializer


class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.all()
    serializer_class = AssignmentSerializer
    permission_classes = [IsTeacherOrReadOnly]
    filterset_class = AssignmentFilter
