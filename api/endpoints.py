from fastapi import APIRouter, status, Query
from typing import List, Optional
from uuid import UUID
from schemas.book import BookCreate, BookResponse, BookStatus
from services.book_service import BookService

router = APIRouter(prefix="/books", tags=["Books"])
book_service = BookService()

@router.get("/", response_model=List[BookResponse], status_code=status.HTTP_200_OK)
async def get_books(
    book_status: Optional[BookStatus] = Query(None, description="Фільтр по статусу"),
    author: Optional[str] = Query(None, description="Фільтр по автору"),
    sort_by: Optional[str] = Query(None, description="Сортування: 'title' або 'year'")
):
    """Отримання списку всіх книг з можливістю фільтрації та сортування."""
    return await book_service.get_all_books(status_filter=book_status, author=author, sort_by=sort_by)

@router.get("/{book_id}", response_model=BookResponse, status_code=status.HTTP_200_OK)
async def get_book(book_id: UUID):
    """Отримання книги за її UUID."""
    return await book_service.get_book_by_id(book_id)

@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(book: BookCreate):
    """Додавання нової книги."""
    return await book_service.add_book(book)

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: UUID):
    """Видалення книги (ідемпотентний метод)."""
    await book_service.delete_book(book_id)
    return