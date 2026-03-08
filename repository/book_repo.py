from models.database import fake_db
from typing import List, Dict, Optional
from uuid import UUID

class BookRepository:
    async def get_all(self) -> List[Dict]:
        return fake_db

    async def get_by_id(self, book_id: UUID) -> Optional[Dict]:
        for book in fake_db:
            if book["id"] == book_id:
                return book
        return None

    async def add(self, book: Dict) -> Dict:
        fake_db.append(book)
        return book

    async def delete(self, book_id: UUID) -> None:
        global fake_db
        fake_db =[book for book in fake_db if book["id"] != book_id]