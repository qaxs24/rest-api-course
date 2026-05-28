from repository.book_repo import BookRepository
from schemas.book import BookCreate, BookStatus
from typing import List, Optional
from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

class BookService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.repo = BookRepository(db)

    async def get_all_books(
        self, limit: int, offset: int, status_filter: Optional[BookStatus] = None, 
        author: Optional[str] = None, sort_by: Optional[str] = None
    ) -> List[dict]:
        return await self.repo.get_all(limit, offset, status_filter, author, sort_by)

    async def get_book_by_id(self, book_id: str) -> dict:
        book = await self.repo.get_by_id(book_id)
        if not book:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Книгу не знайдено")
        return book

    async def add_book(self, book_data: BookCreate) -> dict:
        return await self.repo.add(book_data.model_dump())

    async def delete_book(self, book_id: str) -> None:
        await self.repo.delete(book_id)