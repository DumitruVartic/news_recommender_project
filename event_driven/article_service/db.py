import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("ARTICLES_DATABASE_URL", "postgresql://postgres:postgres@localhost:5433/articles")
engine = create_engine(
    DATABASE_URL,
    pool_size=int(os.getenv("ARTICLES_DB_POOL_SIZE", "50")),
    max_overflow=int(os.getenv("ARTICLES_DB_MAX_OVERFLOW", "100")),
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
