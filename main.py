from fastapi import FastAPI
from contextlib import asynccontextmanager
from api.endpoints import router as books_router
from api.auth import router as auth_router
from models.database import engine, Base
import models.user

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="Library API Secure", lifespan=lifespan)

app.include_router(auth_router)
app.include_router(books_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)