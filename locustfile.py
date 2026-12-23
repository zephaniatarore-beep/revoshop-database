import random

import requests
from locust import HttpUser, LoadTestShape, SequentialTaskSet, between, events, task

HOST = "http://127.0.0.1:5000"
TEST_EMAIL = "dee_andra@example.com"
TEST_PASSWORD = "password123"


@events.test_start.add_listener
def raise_stock(environment, **kwargs):
    # Give every product plenty of stock so 200 users can keep ordering
    for product in requests.get(f"{HOST}/products").json():
        requests.put(f"{HOST}/products/{product['id']}", json={"stock": 1000000})


class ShoppingJourney(SequentialTaskSet):
    def on_start(self):
        response = self.client.post(
            "/auth/login",
            json={"email": TEST_EMAIL, "password": TEST_PASSWORD},
        )
        self.user_id = response.json()["user"]["id"]
        self.product_id = None
        self.order_id = None

    @task
    def get_all_products(self):
        with self.client.get("/products", catch_response=True) as response:
            products = response.json()
            if not products:
                response.failure("No products found")
            else:
                self.product_id = random.choice(products)["id"]

    @task
    def get_one_product(self):
        if self.product_id:
            self.client.get(f"/products/{self.product_id}", name="/products/[id]")

    @task
    def create_order(self):
        if not self.product_id:
            return
        response = self.client.post(
            "/orders",
            json={
                "user_id": self.user_id,
                "items": [{"product_id": self.product_id, "quantity": 1}],
            },
        )
        self.order_id = response.json().get("id") if response.status_code == 201 else None

    @task
    def get_created_order(self):
        if self.order_id:
            self.client.get(f"/orders/{self.order_id}", name="/orders/[id]")


class Shopper(HttpUser):
    host = HOST
    wait_time = between(1, 3)
    tasks = [ShoppingJourney]


class StepLoadShape(LoadTestShape):
    # Start with 50 users, then add 50 more every 30 seconds up to 200
    stages = [
        {"duration": 30, "users": 50, "spawn_rate": 10},
        {"duration": 60, "users": 100, "spawn_rate": 10},
        {"duration": 90, "users": 150, "spawn_rate": 10},
        {"duration": 150, "users": 200, "spawn_rate": 10},
    ]

    def tick(self):
        run_time = self.get_run_time()
        for stage in self.stages:
            if run_time < stage["duration"]:
                return stage["users"], stage["spawn_rate"]
        return None