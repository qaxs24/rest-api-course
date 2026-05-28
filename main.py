from fastapi import FastAPI
from api.endpoints import router

app = FastAPI(
    title="Library API with MongoDB",
    description="API для управління бібліотекою (Mongo Edition)",
    version="4.0.0"
)

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)