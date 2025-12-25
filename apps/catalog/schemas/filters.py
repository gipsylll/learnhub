from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from apps.catalog.models import CourseLevel


class CourseListFilters(BaseModel):
    model_config = ConfigDict(extra="forbid")
    published_only: bool | None = Field(None, description="Фильтр по статусу публикации", examples=[True, False])
    instructor: UUID | None = Field(
        None, description="ID инструктора для фильтрации", examples=["123e4567-e89b-12d3-a456-426614174000"]
    )
    level: CourseLevel | None = Field(
        None,
        description="Уровень сложности",
        examples=[CourseLevel.BEGINNER, CourseLevel.INTERMEDIATE, CourseLevel.ADVANCED],
    )
    tags: list[str] = Field(
        default_factory=list,
        description="Теги для фильтрации (можно указать несколько)",
        examples=[["python", "django", "web"]],
    )
    search: str | None = Field(
        None, max_length=200, description="Поиск по названию и описанию", examples=["Python", "Django"]
    )

    @field_validator("tags", mode="before")
    @classmethod
    def validate_tags(cls, v: list[str] | str | None) -> list[str]:
        if v is None:
            return []
        if isinstance(v, str):
            return [tag.strip() for tag in v.split(",") if tag.strip()]
        if isinstance(v, list):
            return [tag.strip() for tag in v if tag.strip()]
        return []

    @field_validator("search", mode="before")
    @classmethod
    def validate_search(cls, v: str | None) -> str | None:
        if v is None:
            return None
        if isinstance(v, str):
            v = v.strip()
            return v if v else None
        return None


class PaginationParams(BaseModel):
    model_config = ConfigDict(extra="forbid")
    limit: Annotated[int, Field(ge=1, le=100, default=20)] = Field(
        default=20, description="Количество результатов на странице", examples=[20, 50, 100]
    )
    offset: Annotated[int, Field(ge=0, default=0)] = Field(
        default=0, description="Смещение для пагинации", examples=[0, 20, 40]
    )


class SortParams(BaseModel):
    model_config = ConfigDict(extra="forbid")
    order_by: str | None = Field(
        None,
        description="Поле для сортировки (updated_at, -updated_at, created_at, -created_at)",
        examples=["updated_at", "-updated_at", "created_at", "-created_at"],
    )

    @field_validator("order_by")
    @classmethod
    def validate_order_by(cls, v: str | None) -> str | None:
        if v is None:
            return None
        allowed_fields = ["updated_at", "-updated_at", "created_at", "-created_at"]
        if v not in allowed_fields:
            msg = f"Поле сортировки должно быть одним из: {', '.join(allowed_fields)}"
            raise ValueError(msg)
        return v
