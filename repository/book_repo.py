from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete, or_, and_
from models.book import BookModel
from typing import Sequence, Optional, Tuple
from uuid import UUID

class BookRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(
        self, limit: int, cursor: Optional[UUID] = None, status_filter=None, author=None, sort_by=None
    ) -> Tuple[Sequence[BookModel], Optional[UUID]]:
        query = select(BookModel)
        
        if status_filter:
            query = query.where(BookModel.status == status_filter)
        if author:
            query = query.where(BookModel.author.ilike(f"%{author}%"))
            
        if cursor:
            cursor_book = await self.get_by_id(cursor)
            if cursor_book:
                if sort_by == "title":
                    query = query.where(
                        or_(
                            BookModel.title > cursor_book.title,
                            and_(BookModel.title == cursor_book.title, BookModel.id > cursor_book.id)
                        )
                    )
                elif sort_by == "year":
                    query = query.where(
                        or_(
                            BookModel.year > cursor_book.year,
                            and_(BookModel.year == cursor_book.year, BookModel.id > cursor_book.id)
                        )
                    )
                else:
                    query = query.where(BookModel.id > cursor_book.id)
                    
        if sort_by == "title":
            query = query.order_by(BookModel.title, BookModel.id)
        elif sort_by == "year":
            query = query.order_by(BookModel.year, BookModel.id)
        else:
            query = query.order_by(BookModel.id)
            
        query = query.limit(limit + 1)
        
        result = await self.session.execute(query)
        books = list(result.scalars().all())
        
        next_cursor = None
        if len(books) > limit:
            next_cursor = books[-2].id 
            books = books[:-1]
            
        return books, next_cursor

    async def get_by_id(self, book_id: UUID) -> Optional[BookModel]:
        result = await self.session.execute(select(BookModel).where(BookModel.id == book_id))
        return result.scalar_one_or_none()

    async def add(self, book: dict) -> BookModel:
        db_book = BookModel(**book)
        self.session.add(db_book)
        await self.session.commit()
        await self.session.refresh(db_book)
        return db_book

    async def delete(self, book_id: UUID) -> None:
        await self.session.execute(delete(BookModel).where(BookModel.id == book_id))
        await self.session.commit()