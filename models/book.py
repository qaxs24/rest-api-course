from sqlalchemy import Column, String, Integer, Enum as SQLEnum, Uuid
import uuid
from models.database import Base
from schemas.book import BookStatus

class BookModel(Base):
    __tablename__ = "books"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    description = Column(String, nullable=True)
    status = Column(SQLEnum(BookStatus), nullable=False, default=BookStatus.AVAILABLE)
    year = Column(Integer, nullable=False)