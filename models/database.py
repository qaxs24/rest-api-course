import os
from motor.motor_asyncio import AsyncIOMotorClient

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://mongo_admin:password@localhost:27017")

client = AsyncIOMotorClient(MONGODB_URL)
db = client.library_db

async def get_db():
    yield db