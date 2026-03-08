from repository.book_repo import BookRepository
from schemas.book import BookCreate, BookStatus
from typing import List, Optional
from uuid import UUID, uuid4
from fastapi import HTTPException, status

class BookService:
    def __init__(self):
        self.repo = BookRepository()

    async def get_all_books(
        self, 
        status_filter: Optional[BookStatus] = None, 
        author: Optional[str] = None,
        sort_by: Optional[str] = None
    ) -> List[dict]:
        books = await self.repo.get_all()

        if status_filter:
            books = [b for b in books if b["status"] == status_filter]
        if author:
            books = [b for b in books if b["author"].lower() == author.lower()]

        if sort_by == "title":
            books.sort(key=lambda x: x["title"])
        elif sort_by == "year":
            books.sort(key=lambda x: x["year"])

        return books

    async def get_book_by_id(self, book_id: UUID) -> dict:
        book = await self.repo.get_by_id(book_id)
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="Книгу не знайдено"
            )
        return book

    async def add_book(self, book_data: BookCreate) -> dict:
        book_dict = book_data.model_dump()
        book_dict["id"] = uuid4()
        return await self.repo.add(book_dict)

    async def delete_book(self, book_id: UUID) -> None:
        await self.repo.delete(book_id)