from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete
from models.book import BookModel
from typing import Sequence, Optional
from uuid import UUID

class BookRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self, limit: int, offset: int, status_filter=None, author=None, sort_by=None) -> Sequence[BookModel]:
        query = select(BookModel)
        
        if status_filter:
            query = query.where(BookModel.status == status_filter)
        if author:
            query = query.where(BookModel.author.ilike(f"%{author}%"))
            
        if sort_by == "title":
            query = query.order_by(BookModel.title)
        elif sort_by == "year":
            query = query.order_by(BookModel.year)
            
        query = query.limit(limit).offset(offset)
        
        result = await self.session.execute(query)
        return result.scalars().all()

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