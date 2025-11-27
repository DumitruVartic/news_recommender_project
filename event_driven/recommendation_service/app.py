import time

from fastapi import FastAPI, HTTPException

from .engine import Base, SessionLocal, engine
from .models import Recommendation

app = FastAPI(title="Recommendation Service")


@app.on_event("startup")
def startup_create_tables():
    retries = 0
    while True:
        try:
            Base.metadata.create_all(bind=engine)
            print("Recommendation DB tables ready")
            break
        except Exception as exc:
            retries += 1
            if retries % 5 == 0:
                print(f"Waiting for recommender DB... (attempt={retries}) error={exc}")
            time.sleep(1)


@app.get("/recommendations", response_model=list[int])
def get_recommendations(limit: int = 5):
    try:
        with SessionLocal() as db:
            rows = db.query(Recommendation).order_by(Recommendation.created_at.desc()).limit(limit).all()
            return [r.article_id for r in rows]
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
