from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel

T = TypeVar("T")


class StandardResponse(BaseModel, Generic[T]):
    """Standard API response format."""

    data: Optional[T] = None
    meta: Optional[dict[str, Any]] = None
    errors: Optional[list[dict[str, Any]]] = None


class PaginatedMeta(BaseModel):
    """Metadata for cursor-based pagination."""

    next_cursor: Optional[str] = None
    has_more: bool
