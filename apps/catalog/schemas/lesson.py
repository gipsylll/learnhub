from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator


class LessonCreateInput(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "title": "Переменные и типы данных",
                "content": "Изучите основы работы с переменными",
                "video_url": "https://example.com/video.mp4",
                "duration_minutes": 30,
                "order_number": 1,
                "is_mandatory": True,
            }
        },
    )
    title: str = Field(
        ..., min_length=1, max_length=200, description="Название урока", examples=["Переменные и типы данных"]
    )
    content: str = Field(
        default="", max_length=50000, description="Содержимое урока", examples=["Изучите основы работы с переменными"]
    )
    video_url: HttpUrl | None = Field(
        None, max_length=500, description="URL видео урока", examples=["https://example.com/video.mp4"]
    )
    duration_minutes: int = Field(default=0, ge=0, description="Длительность урока в минутах", examples=[30, 45, 60])
    order_number: int = Field(..., gt=0, description="Порядковый номер урока", examples=[1])
    is_mandatory: bool = Field(default=True, description="Обязательный ли урок", examples=[True])

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v: str) -> str:
        if isinstance(v, str):
            v = v.strip()
        if not v:
            msg = "Название урока не может быть пустым"
            raise ValueError(msg)
        return v

    @field_validator("duration_minutes")
    @classmethod
    def validate_duration(cls, v: int) -> int:
        if v < 0:
            msg = "Длительность не может быть отрицательной"
            raise ValueError(msg)
        return v


class LessonUpdateInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str | None = Field(None, min_length=1, max_length=200, description="Название урока")
    content: str | None = Field(None, max_length=50000, description="Содержимое урока")
    video_url: HttpUrl | None = Field(None, max_length=500, description="URL видео урока")
    duration_minutes: int | None = Field(None, ge=0, description="Длительность урока в минутах")
    order_number: int | None = Field(None, gt=0, description="Порядковый номер урока")
    is_mandatory: bool | None = Field(None, description="Обязательный ли урок")

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v: str | None) -> str | None:
        if v is None:
            return None
        if isinstance(v, str):
            v = v.strip()
        if not v:
            msg = "Название урока не может быть пустым"
            raise ValueError(msg)
        return v

    @field_validator("duration_minutes")
    @classmethod
    def validate_duration(cls, v: int | None) -> int | None:
        if v is not None and v < 0:
            msg = "Длительность не может быть отрицательной"
            raise ValueError(msg)
        return v


class LessonDetailOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    module_id: UUID
    title: str
    content: str
    video_url: str | None = None
    duration_minutes: int
    order_number: int
    is_mandatory: bool
    created_at: datetime
    updated_at: datetime
