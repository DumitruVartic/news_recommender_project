import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("RECOMMENDER_DATABASE_URL", "postgresql://postgres:postgres@recommender-db:5432/recommender")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=int(os.getenv("RECOMMENDER_DB_POOL_SIZE", "50")),
    max_overflow=int(os.getenv("RECOMMENDER_DB_MAX_OVERFLOW", "100")),
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()
