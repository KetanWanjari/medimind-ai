"""Base schemas."""
from datetime import datetime
from typing import Any, Generic, Optional, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class BaseSchema(BaseModel):
    """Base schema with common configuration."""
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        use_enum_values=True,
        json_schema_extra={},
    )


class TimestampSchema(BaseSchema):
    """Schema with timestamp fields."""
    created_at: datetime
    updated_at: datetime


class IDSchema(BaseSchema):
    """Schema with ID field."""
    id: UUID


class TimestampIDSchema(TimestampSchema, IDSchema):
    """Schema with ID and timestamps."""
    pass


class SoftDeleteSchema(BaseSchema):
    """Schema with soft delete fields."""
    deleted_at: Optional[datetime] = None
    is_deleted: bool = False


class FullBaseSchema(TimestampIDSchema, SoftDeleteSchema):
    """Full base schema with all common fields."""
    pass


# Generic response types
T = TypeVar("T")


class ResponseSchema(BaseSchema, Generic[T]):
    """Standard response wrapper."""
    success: bool = True
    data: Optional[T] = None
    message: Optional[str] = None
    meta: Optional[dict] = None


class ErrorSchema(BaseSchema):
    """Error response schema."""
    code: int
    message: str
    type: str
    details: Optional[Any] = None


class ErrorResponseSchema(BaseSchema):
    """Error response wrapper."""
    success: bool = False
    error: ErrorSchema


class PaginationParams(BaseSchema):
    """Pagination parameters."""
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")


class PaginatedResponse(BaseSchema, Generic[T]):
    """Paginated response schema."""
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


def create_paginated_response(
    items: list[T],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[T]:
    """Create a paginated response."""
    total_pages = (total + page_size - 1) // page_size
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1,
    )


class SortParams(BaseSchema):
    """Sorting parameters."""
    sort_by: Optional[str] = Field(default=None, description="Field to sort by")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$", description="Sort order")


class FilterParams(BaseSchema):
    """Base filter parameters."""
    pass