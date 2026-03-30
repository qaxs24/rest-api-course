from repository.book_repo import BookRepository
from schemas.book import BookCreate, BookStatus
from typing import Sequence, Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

class BookService:
    def __init__(self, db_session: AsyncSession):
        self.repo = BookRepository(db_session)

    async def get_all_books(
        self, 
        limit: int,
        cursor: Optional[UUID] = None,
        status_filter: Optional[BookStatus] = None, 
        author: Optional[str] = None,
        sort_by: Optional[str] = None
    ) -> dict:
        books, next_cursor = await self.repo.get_all(limit, cursor, status_filter, author, sort_by)
        return {
            "items": books,
            "next_cursor": next_cursor
        }

    async def get_book_by_id(self, book_id: UUID) -> dict:
        book = await self.repo.get_by_id(book_id)
        if not book:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Книгу не знайдено")
        return book

    async def add_book(self, book_data: BookCreate) -> dict:
        return await self.repo.add(book_data.model_dump())

    async def delete_book(self, book_id: UUID) -> None:
        await self.repo.delete(book_id)

        