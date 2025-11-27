import os
import random

from locust import HttpUser, between, task

RECOMMEND_HOST = os.getenv("RECOMMEND_HOST", "http://localhost:8002")

content = "Lorem ipsum " * 40


class ArticleUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def create_and_read(self):
        title = f"Article {random.randint(1, 999999)}"
        self.client.post("/articles", json={"title": title, "content": content})
        self.client.get(f"{RECOMMEND_HOST}/recommendations", name="/recommendations")
