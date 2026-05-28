from pydantic import BaseModel, Field, ConfigDict
from pydantic.functional_validators import BeforeValidator
from typing import Optional, List
from typing_extensions import Annotated
from enum import Enum

PyObjectId = Annotated[str, BeforeValidator(str)]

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
    id: PyObjectId = Field(alias="_id")

    model_config = ConfigDict(populate_by_name=True)