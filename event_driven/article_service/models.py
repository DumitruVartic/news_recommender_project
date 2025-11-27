from sqlalchemy import Column, Integer, String, Text

from .db import Base


class Article(Base):
    __tablename__ = "articles"
    id = Column(Integer, primary_key=True)
    title = Column(String(250))
    content = Column(Text)
