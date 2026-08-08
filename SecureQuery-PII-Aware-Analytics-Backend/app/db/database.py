from sqlalchemy import create_engine

from core.config import settings


engine = create_engine(
    settings.DATABASE_URL,
    echo=False,
    future=True
)

from app.db.session import Base

def create_tables():
    Base.metadata.create_all(bind=engine)