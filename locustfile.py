from locust import HttpUser, between, task

import time, random


class QuickstartUser(HttpUser):
    wait_time = between(1, 2)

    @task
    def get_asset(self):
        # 80% 機率看前 20 頁（測試 Redis Cache 命中率）
        # 20% 機率隨機翻到第 21 ~ 9999 頁（測試 50 萬筆資料的深層查詢極限）
        if random.random() < 0.8:
            page = random.randint(0, 19)
        else:
            page = random.randint(20, 9999)

        skip = page * 50
        self.client.get(f"/assets?skip={skip}&limit=50", name="/assets") # 主管查看所有資產

    @task(3)
    def view_signal_asset(self):
        asset_id = random.randint(500, 450000)
        self.client.get(f"/assets/{asset_id}",name="/assets/[asset_id]")
        time.sleep(1)

    @task
    def get_repair(self):
        # 80% 機率看前 20 頁（測試 Redis Cache 命中率）
        # 20% 機率隨機翻到第 21 ~ 9999 頁（測試 50 萬筆資料的深層查詢極限）
        if random.random() < 0.8:
            page = random.randint(0, 19)
        else:
            page = random.randint(20, 9999)

        skip = page * 50
        self.client.get(f"/repair-requests?skip={skip}&limit=50", name="/repair-requests") # 主管查看所有維修單



    def on_start(self):
        response = self.client.post("/auth/token", data={"username": "1", "password": "Test@123456"})
        # print(response.text)
        # print(response.status_code)
        token = response.json()["access_token"]

        self.client.headers.update({
            "Authorization": f"Bearer {token}"
        })