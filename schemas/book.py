from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from uuid import UUID
from enum import Enum


class BookStatus(str, Enum):
    AVAILABLE = "available"
    ISSUED = "issued"

class BookBase(BaseModel):
    title: str = Field(..., description="Назва книги")
    author: str = Field(..., description="Автор книги")
    description: Optional[str] = Field(None, description="Опис книги")
    status: BookStatus = Field(..., description="Статус книги")
    year: int = Field(..., description="Рік випуску")

class BookCreate(BookBase):
    pass

class BookResponse(BookBase):
    id: UUID
    model_config = ConfigDict(from_attributes=True)

class PaginatedBookResponse(BaseModel):
    items: List[BookResponse]
    next_cursor: Optional[UUID] = None