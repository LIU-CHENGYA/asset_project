from locust import HttpUser, between, task

import time, random


class QuickstartUser(HttpUser):
    wait_time = between(1, 2)

    # --- 1. 主鍵與分頁查詢（測試分頁與 Cache 效果） ---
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
        asset_id = random.randint(1,500000)
        self.client.get(f"/assets/{asset_id}",name="/assets/[asset_id]")
        time.sleep(1)

    # --- 2. 非主鍵欄位查詢（這幾支就是用來驗證 Index 效果的主角！） ---
    @task(4)
    def get_assets_by_custodian(self):
        # 假設員工 ID 範圍是 1 ~ 5000（請依你 seed.py 的實際員工數量調整）
        custodian_id = random.randint(1, 99)
        self.client.get(f"/assets/by-custodian/{custodian_id}", name="/assets/by-custodian/[id]") # 主管可以查看特定員工的所有資產

    @task(4)
    def get_repairs_by_employee(self):
        requester_id = random.randint(1, 10000)
        self.client.get(f"/repair-requests/by-employee/{requester_id}", name="/repairs/by-employee/[id]") # ## 資產管理主管查看特定員工的所有申請單

    @task(2)
    def get_repairs_by_status(self):
        status = random.choice(["cancelled", "under_review", "approve_and_under_maintenance","rejected","completed"])
        self.client.get(f"/repair-requests/by-status/{status}", name="/repairs/by-status/[status]") # 資產管理主管查看申請單 依工單狀態篩選



    def on_start(self):
        response = self.client.post("/auth/token", data={"username": "1", "password": "Test@123456"})
        # print(response.text)
        # print(response.status_code)
        token = response.json()["access_token"]

        self.client.headers.update({
            "Authorization": f"Bearer {token}"
        })