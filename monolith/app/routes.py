from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from . import models, schemas
from .db import get_db
from .recommender import recommend

router = APIRouter()


@router.post("/articles", response_model=schemas.ArticleOut)
def create_article(article: schemas.ArticleCreate, db: Session = Depends(get_db)):
    db_article = models.Article(title=article.title, content=article.content)
    db.add(db_article)
    db.commit()
    db.refresh(db_article)
    return db_article


@router.get("/recommendations")
def get_recommendations(db: Session = Depends(get_db)):
    articles = db.query(models.Article).all()
    return recommend(articles)
