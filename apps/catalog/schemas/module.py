from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

if TYPE_CHECKING:
    from apps.catalog.schemas.lesson import LessonDetailOutput


class ModuleCreateInput(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "title": "Введение в Python",
                "description": "Основы синтаксиса Python",
                "order_number": 1,
                "is_mandatory": True,
            }
        },
    )
    title: str = Field(..., min_length=1, max_length=200, description="Название модуля", examples=["Введение в Python"])
    description: str = Field(
        default="", max_length=5000, description="Описание модуля", examples=["Основы синтаксиса Python"]
    )
    order_number: int = Field(..., gt=0, description="Порядковый номер модуля", examples=[1])
    is_mandatory: bool = Field(default=True, description="Обязательный ли модуль", examples=[True])

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v: str) -> str:
        if isinstance(v, str):
            v = v.strip()
        if not v:
            msg = "Название модуля не может быть пустым"
            raise ValueError(msg)
        return v


class ModuleUpdateInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str | None = Field(None, min_length=1, max_length=200, description="Название модуля")
    description: str | None = Field(None, max_length=5000, description="Описание модуля")
    order_number: int | None = Field(None, gt=0, description="Порядковый номер модуля")
    is_mandatory: bool | None = Field(None, description="Обязательный ли модуль")

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v: str | None) -> str | None:
        if v is None:
            return None
        if isinstance(v, str):
            v = v.strip()
        if not v:
            msg = "Название модуля не может быть пустым"
            raise ValueError(msg)
        return v


class ModuleDetailOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    course_id: UUID
    title: str
    description: str
    order_number: int
    is_mandatory: bool
    lessons: list["LessonDetailOutput"] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    @computed_field  # type: ignore[prop-decorator]
    @property  # type: ignore[misc]
    def lessons_count(self) -> int:
        return len(self.lessons)
