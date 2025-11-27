import os

from redis import Redis

# default to localhost so local runners connect to host-mapped Redis
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
redis = Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
STREAM_KEY = "article_events"


def publish_article_event(article_id: int):
    redis.xadd(STREAM_KEY, {"type": "article.created", "id": article_id})
