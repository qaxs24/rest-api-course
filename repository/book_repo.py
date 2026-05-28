from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import List, Optional

class BookRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.books

    async def get_all(self, limit: int, offset: int, status_filter=None, author=None, sort_by=None) -> List[dict]:
        query = {}
        if status_filter:
            query["status"] = status_filter
        if author:
            query["author"] = {"$regex": author, "$options": "i"}

        cursor = self.collection.find(query)
        
        if sort_by == "title":
            cursor = cursor.sort("title", 1)
        elif sort_by == "year":
            cursor = cursor.sort("year", 1)
            
        cursor = cursor.skip(offset).limit(limit)
        return await cursor.to_list(length=limit)

    async def get_by_id(self, book_id: str) -> Optional[dict]:
        return await self.collection.find_one({"_id": ObjectId(book_id)})

    async def add(self, book: dict) -> dict:
        result = await self.collection.insert_one(book)
        book["_id"] = result.inserted_id
        return book

    async def delete(self, book_id: str) -> bool:
        response = await self.collection.delete_one({"_id": ObjectId(book_id)})
        return response.deleted_count > 0