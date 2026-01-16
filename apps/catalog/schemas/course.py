from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

from apps.catalog.models import Course, CourseLevel


class CoursePrerequisiteOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    required_course_id: UUID
    required_course_title: str


class CourseCreateInput(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "title": "Python для начинающих",
                "description": "Изучите основы Python",
                "level": "beginner",
                "tags": ["python", "programming"],
                "is_published": False,
            }
        },
    )
    title: str = Field(
        ..., min_length=1, max_length=200, description="Название курса", examples=["Python для начинающих"]
    )
    description: str = Field(
        default="", max_length=5000, description="Описание курса", examples=["Изучите основы Python программирования"]
    )
    level: CourseLevel = Field(
        default=CourseLevel.BEGINNER, description="Уровень сложности", examples=[CourseLevel.BEGINNER]
    )
    tags: list[str] = Field(
        default_factory=list,
        max_length=10,
        description="Список тегов курса",
        examples=[["python", "programming", "beginner"]],
    )
    is_published: bool = Field(default=False, description="Опубликован ли курс", examples=[False])

    @field_validator("tags", mode="before")
    @classmethod
    def validate_tags(cls, v: list[str] | None) -> list[str]:
        if v is None:
            return []
        if len(v) > 10:
            msg = "Максимальное количество тегов: 10"
            raise ValueError(msg)
        unique_tags = list(dict.fromkeys(tag.strip() for tag in v if tag.strip()))
        return unique_tags[:10]

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v: str) -> str:
        if isinstance(v, str):
            v = v.strip()
        if not v:
            msg = "Название курса не может быть пустым"
            raise ValueError(msg)
        return v


class CourseUpdateInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str | None = Field(None, min_length=1, max_length=200, description="Название курса")
    description: str | None = Field(None, max_length=5000, description="Описание курса")
    level: CourseLevel | None = Field(None, description="Уровень сложности")
    tags: list[str] | None = Field(None, max_length=10, description="Список тегов курса")
    is_published: bool | None = Field(None, description="Опубликован ли курс")

    @field_validator("tags", mode="before")
    @classmethod
    def validate_tags(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return None
        if len(v) > 10:
            msg = "Максимальное количество тегов: 10"
            raise ValueError(msg)
        unique_tags = list(dict.fromkeys(tag.strip() for tag in v if tag.strip()))
        return unique_tags[:10]

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v: str | None) -> str | None:
        if v is None:
            return None
        if isinstance(v, str):
            v = v.strip()
        if not v:
            msg = "Название курса не может быть пустым"
            raise ValueError(msg)
        return v


class CoursePrerequisiteInput(BaseModel):
    model_config = ConfigDict()
    required_course_id: UUID = Field(..., description="ID требуемого курса")


class InstructorInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    username: str
    email: str
    full_name: str | None = None


class CourseListOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str
    instructor_id: UUID | None = None
    instructor_name: str | None = None
    is_published: bool
    level: CourseLevel
    tags: list[str]
    modules_count: int = 0
    rating: float | None = None
    reviews_count: int = 0
    created_at: datetime

    @classmethod
    def from_model(cls, course: Course) -> "CourseListOutput":
        from apps.catalog.models import CourseReview

        reviews = CourseReview.objects.filter(course=course)
        reviews_count = reviews.count()
        rating = None
        if reviews_count > 0:
            rating = round(sum(r.rating for r in reviews) / reviews_count, 1)

        return cls(
            id=course.id,
            title=course.title,
            description=course.description,
            instructor_id=course.instructor.id if course.instructor else None,
            instructor_name=course.instructor.get_full_name() if course.instructor else None,
            is_published=course.is_published,
            level=CourseLevel(course.level),
            tags=course.tags,
            modules_count=course.modules.count(),
            rating=rating,
            reviews_count=reviews_count,
            created_at=course.created_at,
        )


class CourseDetailOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str
    instructor: InstructorInfo | None = None
    is_published: bool
    level: CourseLevel
    tags: list[str]
    modules: list["ModuleDetailOutput"] = Field(default_factory=list)
    prerequisites: list[CoursePrerequisiteOutput] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def modules_count(self) -> int:
        return len(self.modules)

    @computed_field
    @property
    def total_lessons_count(self) -> int:
        return sum(module.lessons_count for module in self.modules)
