from __future__ import annotations

import random
from datetime import date, timedelta

from core.db import get_db, utc_now
from core.registry import seed_registry

FIRST_NAMES = ["Amine", "Salma", "Youssef", "Imane", "Omar", "Lina", "Mehdi", "Nour", "Aya", "Karim"]
LAST_NAMES = ["Bennani", "El Idrissi", "Alaoui", "Tazi", "Amrani", "Fassi", "Ziani", "Berrada"]
STATUSES = ["active", "active", "active", "suspended", "closed"]


def seed_demo_data(force: bool = False) -> None:
    seed_registry()
    with get_db() as conn:
        existing = conn.execute("SELECT COUNT(*) AS n FROM customers").fetchone()["n"]
        if existing and not force:
            return
        if force:
            conn.execute("DELETE FROM transactions")
            conn.execute("DELETE FROM customers")
        rng = random.Random(42)
        now = utc_now()
        customer_ids = []
        for i in range(1, 31):
            customer_id = f"CUS-{i:04d}"
            customer_ids.append(customer_id)
            first = rng.choice(FIRST_NAMES)
            last = rng.choice(LAST_NAMES)
            full_name = f"{first} {last}"
            email = f"customer{i:02d}@example.test"
            phone = f"+212 600 00 {i:02d} {i:02d}"
            national_id = f"AA{i:06d}"
            balance = None if i in {7, 19, 26} else round(rng.uniform(120, 22000), 2)
            currency = "MAD" if i != 29 else "EUR"
            status = rng.choice(STATUSES)
            created = (date(2023, 1, 1) + timedelta(days=rng.randint(0, 1000))).isoformat()
            conn.execute(
                "INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (customer_id, full_name, email, phone, national_id, balance, currency, status, created),
            )
        for i in range(1, 91):
            customer_id = rng.choice(customer_ids)
            currency = "MAD" if customer_id != "CUS-0029" else "EUR"
            amount = round(rng.uniform(50, 4500), 2)
            transaction_date = (date(2025, 1, 1) + timedelta(days=rng.randint(0, 700))).isoformat()
            status = rng.choice(["completed", "completed", "completed", "pending", "failed"])
            description = f"Synthetic transaction ref {i:03d}"
            conn.execute(
                "INSERT INTO transactions VALUES (?, ?, ?, ?, ?, ?, ?)",
                (f"TX-{i:05d}", customer_id, amount, currency, transaction_date, status, description),
            )
