from locust import HttpUser, between, task

import time, random


class QuickstartUser(HttpUser):
    wait_time = between(1, 2)

    @task
    def get_asset(self):
        self.client.get("/assets") # 主管查看所有資產

    @task(3)
    def view_signal_asset(self):
        asset_id = random.randint(500, 9000)
        self.client.get(f"/assets/{asset_id}",name="/assets/[asset_id]")
        time.sleep(1)

    @task
    def get_repair(self):
        self.client.get("/repair-requests") # 主管查看所有維修單



    def on_start(self):
        response = self.client.post("/auth/token", data={"username": "1", "password": "admin123"})
        # print(response.text)
        # print(response.status_code)
        token = response.json()["access_token"]

        self.client.headers.update({
            "Authorization": f"Bearer {token}"
        })