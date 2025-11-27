import random

from locust import HttpUser, between, task


class MonolithUser(HttpUser):
    host = "http://localhost:8000"
    wait_time = between(1, 3)

    @task
    def create_and_read(self):
        title = f"Monolith Article {random.randint(1, 999999)}"

        self.client.post("/articles", json={"title": title, "content": "Lorem ipsum " * 40}, name="/articles-monolith")

        self.client.get("/recommendations", name="/recommendations-monolith")


class EDAUser(HttpUser):
    host = "http://localhost:8001"
    wait_time = between(1, 3)

    @task
    def create_and_read(self):
        title = f"EDA Article {random.randint(1, 999999)}"

        self.client.post("/articles", json={"title": title, "content": "Lorem ipsum " * 40}, name="/articles-eda")

        self.client.get("http://localhost:8002/recommendations", name="/recommendations-eda")
