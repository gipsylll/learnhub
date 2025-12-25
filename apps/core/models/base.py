from .soft_delete import SoftDeleteMixin
from .timestamped import TimeStampedModel
from .uuid_primary import UUIDPrimaryKeyModel


class BaseModel(SoftDeleteMixin, TimeStampedModel, UUIDPrimaryKeyModel):
    class Meta:
        abstract = True
        ordering = ("-created_at",)
