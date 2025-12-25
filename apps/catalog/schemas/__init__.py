from apps.catalog.schemas.course import (
    CourseCreateInput,
    CourseDetailOutput,
    CourseListOutput,
    CoursePrerequisiteInput,
    CourseUpdateInput,
)
from apps.catalog.schemas.filters import CourseListFilters, PaginationParams, SortParams
from apps.catalog.schemas.lesson import LessonCreateInput, LessonDetailOutput, LessonUpdateInput
from apps.catalog.schemas.module import ModuleCreateInput, ModuleDetailOutput, ModuleUpdateInput

LessonDetailOutput.model_rebuild()
ModuleDetailOutput.model_rebuild()
CourseDetailOutput.model_rebuild()
__all__ = [
    "CourseCreateInput",
    "CourseDetailOutput",
    "CourseListFilters",
    "CourseListOutput",
    "CoursePrerequisiteInput",
    "CourseUpdateInput",
    "LessonCreateInput",
    "LessonDetailOutput",
    "LessonUpdateInput",
    "ModuleCreateInput",
    "ModuleDetailOutput",
    "ModuleUpdateInput",
    "PaginationParams",
    "SortParams",
]
