import os
import time

from redis import Redis, ResponseError

from shared.events import REDIS_HOST, REDIS_PORT, STREAM_KEY

from .engine import Base, SessionLocal, engine
from .models import ProcessedEvent, Recommendation

redis = Redis(
    host=os.getenv("REDIS_HOST", REDIS_HOST), port=int(os.getenv("REDIS_PORT", REDIS_PORT)), decode_responses=True
)

GROUP_NAME = os.getenv("REDIS_CONSUMER_GROUP", "recommendation_group")
CONSUMER_NAME = os.getenv("REDIS_CONSUMER_NAME", f"worker-{os.getpid()}")


def ensure_consumer_group():
    try:
        redis.xgroup_create(STREAM_KEY, GROUP_NAME, id="0", mkstream=True)
        print("Created consumer group", GROUP_NAME)
    except ResponseError as exc:
        msg = str(exc)
        if "BUSYGROUP" in msg or "group name already exists" in msg:
            print("Consumer group already exists")
        else:
            print("XGROUP create error:", exc)


def process_message(db, msg_id: str, data: dict) -> None:
    existing = db.query(ProcessedEvent).filter_by(event_id=msg_id).first()
    if existing:
        return

    article_id = None
    if "id" in data:
        try:
            article_id = int(data.get("id"))
        except Exception:
            article_id = None

    rec = None
    if article_id is not None:
        rec = db.query(Recommendation).filter_by(article_id=article_id).first()
        if not rec:
            rec = Recommendation(article_id=article_id, score=0)
            db.add(rec)

    pe = ProcessedEvent(event_id=msg_id)
    db.add(pe)
    db.commit()


def run_worker():
    print("Recommendation worker starting…")

    r_retries = 0
    while True:
        try:
            redis.ping()
            break
        except Exception as exc:
            r_retries += 1
            if r_retries % 5 == 0:
                print(f"Waiting for Redis... attempt={r_retries} error={exc}")
            time.sleep(1)

    db_retries = 0
    while True:
        try:
            Base.metadata.create_all(bind=engine)
            break
        except Exception as exc:
            db_retries += 1
            if db_retries % 5 == 0:
                print(f"Waiting for recommender DB... attempt={db_retries} error={exc}")
            time.sleep(1)

    ensure_consumer_group()

    print("Worker ready — entering main loop")

    while True:
        try:
            entries = redis.xreadgroup(GROUP_NAME, CONSUMER_NAME, {STREAM_KEY: ">"}, count=10, block=5000)
            if not entries:
                continue

            for stream, values in entries:
                for msg_id, data in values:
                    print("Received message", msg_id, data)
                    try:
                        with SessionLocal() as db:
                            process_message(db, msg_id, data)
                            redis.xack(STREAM_KEY, GROUP_NAME, msg_id)
                    except Exception as e:
                        print("Error processing message", msg_id, e)
        except Exception as exc:
            print("Worker exception, sleeping briefly:", exc)
            time.sleep(1)


if __name__ == "__main__":
    run_worker()
