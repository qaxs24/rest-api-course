from fastapi import APIRouter, status, Query, Depends, Request
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from api.deps import get_current_user, get_optional_current_user
from api.rate_limiter import rate_limit
from models.user import UserModel
from schemas.book import BookCreate, BookResponse, BookStatus
from services.book_service import BookService
from models.database import get_db

router = APIRouter(prefix="/books", tags=["Books"])

def get_book_service(db: AsyncSession = Depends(get_db)) -> BookService:
    return BookService(db)

@router.get("/", response_model=List[BookResponse], status_code=status.HTTP_200_OK, dependencies=[Depends(rate_limit)])
async def get_books(
    limit: int = Query(10, ge=1, le=100, description="Кількість записів (Limit)"),
    offset: int = Query(0, ge=0, description="Пропуск записів (Offset)"),
    book_status: Optional[BookStatus] = Query(None, description="Фільтр по статусу"),
    author: Optional[str] = Query(None, description="Фільтр по автору"),
    sort_by: Optional[str] = Query(None, description="Сортування: 'title' або 'year'"),
    service: BookService = Depends(get_book_service),
    current_user: Optional[UserModel] = Depends(get_optional_current_user)
):
    """Отримання списку книг з пагінацією та Rate Limiter (2 для анонімів, 10 для авторизованих)."""
    return await service.get_all_books(limit, offset, book_status, author, sort_by)

@router.get("/{book_id}", response_model=BookResponse, status_code=status.HTTP_200_OK)
async def get_book(
    book_id: UUID, 
    service: BookService = Depends(get_book_service),
    current_user: UserModel = Depends(get_current_user)
):
    """Отримання книги за ID."""
    return await service.get_book_by_id(book_id)

@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    book: BookCreate, 
    service: BookService = Depends(get_book_service),
    current_user: UserModel = Depends(get_current_user)
):
    """Додавання нової книги."""
    return await service.add_book(book)

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: UUID, 
    service: BookService = Depends(get_book_service),
    current_user: UserModel = Depends(get_current_user)
):
    """Видалення книги."""
    await service.delete_book(book_id)
    return