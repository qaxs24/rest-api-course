from fastapi import APIRouter, status, Query, Depends
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from schemas.book import BookCreate, BookResponse, BookStatus, PaginatedBookResponse
from services.book_service import BookService
from models.database import get_db

router = APIRouter(prefix="/books", tags=["Books"])

def get_book_service(db: AsyncSession = Depends(get_db)) -> BookService:
    return BookService(db)

@router.get("/", response_model=PaginatedBookResponse, status_code=status.HTTP_200_OK)
async def get_books(
    limit: int = Query(10, ge=1, le=100, description="Кількість записів (Limit)"),
    cursor: Optional[UUID] = Query(None, description="Курсор (ID останньої книги)"),
    book_status: Optional[BookStatus] = Query(None, description="Фільтр по статусу"),
    author: Optional[str] = Query(None, description="Фільтр по автору"),
    sort_by: Optional[str] = Query(None, description="Сортування: 'title' або 'year'"),
    service: BookService = Depends(get_book_service)
):
    """Отримання списку книг з Cursor пагінацією."""
    return await service.get_all_books(limit, cursor, book_status, author, sort_by)

@router.get("/{book_id}", response_model=BookResponse, status_code=status.HTTP_200_OK)
async def get_book(book_id: UUID, service: BookService = Depends(get_book_service)):
    return await service.get_book_by_id(book_id)

@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(book: BookCreate, service: BookService = Depends(get_book_service)):
    return await service.add_book(book)

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: UUID, service: BookService = Depends(get_book_service)):
    await service.delete_book(book_id)
    return