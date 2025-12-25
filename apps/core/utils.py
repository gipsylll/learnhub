from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError
from rest_framework import status
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.response import Response

T = TypeVar("T", bound=BaseModel)


def pydantic_to_drf_response(pydantic_model: BaseModel, status_code: int = status.HTTP_200_OK) -> Response:
    return Response(pydantic_model.model_dump(), status=status_code)


def validate_pydantic_request(schema_class: type[T], data: dict[str, Any]) -> T:
    try:
        return schema_class(**data)
    except ValidationError as e:
        errors: dict[str, list[str]] = {}
        for error in e.errors():
            field = ".".join(str(loc) for loc in error["loc"])
            message = error["msg"]
            if field not in errors:
                errors[field] = []
            errors[field].append(message)
        raise DRFValidationError(errors) from e


def serialize_django_model(model_instance: Any) -> dict[str, Any]:
    from django.db.models import Model
    from pydantic import BaseModel as PydanticBaseModel

    if isinstance(model_instance, PydanticBaseModel):
        return model_instance.model_dump()
    if isinstance(model_instance, Model):
        from django.forms.models import model_to_dict

        data = model_to_dict(model_instance)
        for field in model_instance._meta.fields:
            if hasattr(field, "related_model"):
                field_id_name = f"{field.name}_id"
                if hasattr(model_instance, field_id_name):
                    data[field_id_name] = getattr(model_instance, field_id_name)
        return data
    return {}
