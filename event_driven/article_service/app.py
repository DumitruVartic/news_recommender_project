import os

import requests
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from shared.events import publish_article_event

from .db import Base, engine, get_db
from .models import Article
from .schemas import ArticleCreate, ArticleOut

RECOMMENDATION_SERVICE_HOST = os.getenv("RECOMMENDATION_SERVICE_HOST", "http://localhost:8002")

Base.metadata.create_all(bind=engine)
app = FastAPI()


@app.post("/articles", response_model=ArticleOut)
def create_article(article: ArticleCreate, db: Session = Depends(get_db)):
    dbA = Article(title=article.title, content=article.content)
    db.add(dbA)
    db.commit()
    db.refresh(dbA)
    publish_article_event(dbA.id)
    return dbA


@app.get("/recommendations")
def get_recommendations():
    try:
        resp = requests.get(f"{RECOMMENDATION_SERVICE_HOST}/recommendations", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=str(exc))
