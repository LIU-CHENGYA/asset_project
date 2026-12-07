
# seed.py

import random
import datetime
from datetime import timezone, timedelta

from sqlmodel import SQLModel
from sqlalchemy import insert

from src.database import engine
from src.models.user import (
    UserDB,
    UserRole)
from src.models.asset import (
    AssetDB,
    Status
)
from src.models.repair import (
    RepairRequestDB,
    RepairRequestStatus
)
from src.routers.auth import get_password_hash


# ==========================================
# Configuration
# ==========================================

NUM_USERS = 100
NUM_ASSETS = 500_000
NUM_REPAIRS = 10_000

BATCH_SIZE = 500

TEST_PASSWORD = "Test@123456"

random.seed(32)


# ==========================================
# Basic data
# ==========================================

departments = [
    "資訊部",
    "人資部",
    "財務部",
    "行銷部",
    "業務部",
    "研發部",
    "行政部",
    "製造部",
    "客服部",
    "管理部",
]

asset_categories = [
    "Laptop",
    "Desktop",
    "Monitor",
    "Keyboard",
    "Mouse",
    "Printer",
    "Server",
    "Mobile Phone",
    "Tablet",
    "Network Equipment",
]

brands = [
    "Dell",
    "HP",
    "Lenovo",
    "ASUS",
    "Acer",
    "Apple",
    "Samsung",
    "LG",
    "Logitech",
]

suppliers = [
    "供應商 A",
    "供應商 B",
    "供應商 C",
    "供應商 D",
    "供應商 E",
]

asset_statuses = [
    Status.AVAILABLE,
    Status.IN_USE,
    Status.UNDER_MAINTENANCE,
    Status.RETIRED,
]

repair_statuses = [
    RepairRequestStatus.UNDER_REVIEW,
    RepairRequestStatus.APPROVED_AND_UNDER_MAINTENANCE,
    RepairRequestStatus.REJECTED,
    RepairRequestStatus.COMPLETED,
    RepairRequestStatus.CANCELLED,
]


# ==========================================
# Helpers
# ==========================================

def random_date(start_year=2021, end_year=2026):
    start = datetime.date(start_year, 1, 1)
    end = datetime.date(end_year, 12, 1)

    days = (end - start).days

    return start + datetime.timedelta(
        days=random.randint(0, days)
    )


def random_datetime():
    start = datetime.datetime(
        2025, 1, 1, tzinfo=timezone.utc
    )

    end = datetime.datetime.now(timezone.utc)

    seconds = int((end - start).total_seconds())

    return start + timedelta(
        seconds=random.randint(0, seconds)
    )


def batch_insert(conn, model, records, id_column):
    """
    使用 SQLAlchemy Core 批次 INSERT，
    並透過 RETURNING 取得 PostgreSQL 自動產生的 ID。
    """

    ids = []

    table = model.__table__

    for i in range(0, len(records), BATCH_SIZE):
        batch = records[i:i + BATCH_SIZE]

        stmt = (
            insert(table)
            .returning(id_column)
        )

        result = conn.execute(stmt, batch)

        ids.extend(result.scalars().all())

        print(
            f"{model.__tablename__}: "
            f"{min(i + BATCH_SIZE, len(records))}"
            f"/{len(records)}"
        )

    return ids


# ==========================================
# 1. Generate Employees
# ==========================================

def generate_users():
    users = []

    # 共用測試密碼，避免重複執行密碼雜湊
    hashed_password = get_password_hash(TEST_PASSWORD)

    for i in range(2, NUM_USERS + 1):

        # 前 15 位為資產管理主管
        role = (
            UserRole.ASSET_MANAGER
            if i <= 15
            else UserRole.EMPLOYEE
        )

        users.append({
            "name": f"Employee_{i:03d}",
            "department": random.choice(departments),
            "role": role,
            "hashed_password": hashed_password,
        })

    return users


# ==========================================
# 2. Generate Assets
# ==========================================

def generate_assets(employee_ids):
    assets = []

    for i in range(1, NUM_ASSETS + 1):

        purchase_date = random_date(2021, 2026)

        status = random.choices(
            asset_statuses,
            weights=[30, 50, 15, 5],
            k=1
        )[0]

        assets.append({
            "name": f"{random.choice(asset_categories)}_{i:05d}",
            "category": random.choice(asset_categories),
            "brand": random.choice(brands),
            "model": f"Model-{random.randint(100, 9999)}",
            "specifications": (
                f"CPU: Intel Core i{random.randint(3, 9)}, "
                f"RAM: {random.choice([8, 16, 32, 64])}GB"
            ),
            "supplier": random.choice(suppliers),
            "purchase_date": purchase_date,
            "purchase_price": round(random.uniform(1000, 100000), 2),
            "warranty_expiry": purchase_date + timedelta(
                days=random.choice([365, 730, 1095])
            ),
            "department": random.choice(departments),

            "custodian_id": (
                random.choice(employee_ids)
                if status == Status.IN_USE
                else None
            ),

            "status": status,
        })

    return assets


# ==========================================
# 3. Generate Repair Requests
# ==========================================

def generate_repairs(employee_ids, asset_ids):
    repairs = []

    fault_descriptions = [
        "電腦無法正常開機",
        "螢幕出現異常閃爍",
        "鍵盤部分按鍵失效",
        "滑鼠無法正常移動",
        "設備過熱且運作速度緩慢",
        "網路連線不穩定",
        "電池無法正常充電",
        "設備出現異常聲響",
        "系統經常發生當機",
        "設備外觀損壞",
    ]

    solutions = [
        "更換故障零件",
        "重新安裝作業系統",
        "更新設備驅動程式",
        "送交原廠維修",
        "更換全新設備",
        "清潔設備並進行測試",
    ]

    for i in range(1, NUM_REPAIRS + 1):

        requested_at = random_datetime()

        status = random.choices(
            repair_statuses,
            weights=[20, 20, 10, 40, 10],
            k=1
        )[0]

        reviewed_at = None
        completed_at = None
        reviewer_id = None
        repair_solution = None
        repair_cost = None
        vendor_technician = None

        if status != RepairRequestStatus.UNDER_REVIEW:
            reviewed_at = requested_at + timedelta(
                hours=random.randint(1, 72)
            )

            # 審核者使用前 5 位主管
            reviewer_id = random.choice(employee_ids[:5])

        if status == RepairRequestStatus.APPROVED_AND_UNDER_MAINTENANCE:
            repair_solution = random.choice(solutions)

        elif status == RepairRequestStatus.COMPLETED:
            repair_solution = random.choice(solutions)

            completed_at = reviewed_at + timedelta(
                days=random.randint(1, 14)
            )

            repair_cost = round(
                random.uniform(300, 15000), 2
            )

            vendor_technician = (
                f"Technician_{random.randint(1, 50):02d}"
            )

        elif status == RepairRequestStatus.REJECTED:
            repair_solution = "經審核後不符合維修申請條件"

        elif status == RepairRequestStatus.CANCELLED:
            reviewer_id = None

        repairs.append({
            "asset_id": random.choice(asset_ids),
            "requester_id": random.choice(employee_ids[5:]),
            "reviewer_id": reviewer_id,

            "requested_at": requested_at,
            "reviewed_at": reviewed_at,
            "completed_at": completed_at,

            "fault_description": random.choice(
                fault_descriptions
            ),

            "repair_solution": repair_solution,
            "repair_cost": repair_cost,
            "vendor_technician": vendor_technician,

            "status": status,
        })

    return repairs


# ==========================================
# Main
# ==========================================

def seed_database():

    print("Starting database seeding...")

    # 確保資料表已建立
    SQLModel.metadata.create_all(engine)

    with engine.begin() as conn:

        # 1. Employees
        print("\n[1/3] Inserting employees...")

        users = generate_users()

        employee_ids = batch_insert(
            conn,
            UserDB,
            users,
            UserDB.employee_id
        )

        # 2. Assets
        print("\n[2/3] Inserting assets...")

        assets = generate_assets(employee_ids)

        asset_ids = batch_insert(
            conn,
            AssetDB,
            assets,
            AssetDB.asset_id
        )

        # 3. Repair Requests
        print("\n[3/3] Inserting repair requests...")

        repairs = generate_repairs(
            employee_ids,
            asset_ids
        )

        repair_ids = batch_insert(
            conn,
            RepairRequestDB,
            repairs,
            RepairRequestDB.request_id
        )

    print("\n========== Seeding Completed ==========")

    print(f"Employees: {len(employee_ids)}")
    print(f"Assets: {len(asset_ids)}")
    print(f"Repair Requests: {len(repair_ids)}")

    print("\n========== Test Account ==========")

    print(f"Manager employee_id: {employee_ids[0]}")
    print(f"Password: {TEST_PASSWORD}")

    print("========================================")


if __name__ == "__main__":
    seed_database()
