import os
from datetime import date, datetime
from decimal import Decimal

import httpx
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from models.customer import Customer

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL", "http://mock-server:5000")


def fetch_all_customers_from_flask() -> list[dict]:
    """Fetch all customers from the Flask mock server, handling pagination."""
    all_customers: list[dict] = []
    page = 1
    limit = 100

    while True:
        response = httpx.get(
            f"{MOCK_SERVER_URL}/api/customers",
            params={"page": page, "limit": limit},
            timeout=30.0,
        )
        response.raise_for_status()
        data = response.json()

        customers = data.get("data", [])
        if not customers:
            break

        all_customers.extend(customers)

        total = data.get("total", 0)
        if page * limit >= total:
            break

        page += 1

    return all_customers


def parse_customer_record(record: dict) -> dict:
    """Parse raw JSON record into proper Python types for the DB model."""
    dob = record.get("date_of_birth")
    if dob and isinstance(dob, str):
        dob = date.fromisoformat(dob)

    created = record.get("created_at")
    if created and isinstance(created, str):
        created = datetime.fromisoformat(created)

    balance = record.get("account_balance")
    if balance is not None:
        balance = Decimal(str(balance))

    return {
        "customer_id": record["customer_id"],
        "first_name": record["first_name"],
        "last_name": record["last_name"],
        "email": record["email"],
        "phone": record.get("phone"),
        "address": record.get("address"),
        "date_of_birth": dob,
        "account_balance": balance,
        "created_at": created,
    }


def upsert_customers(db: Session, records: list[dict]) -> int:
    """Upsert customer records into PostgreSQL. Returns count of records processed."""
    if not records:
        return 0

    parsed = [parse_customer_record(r) for r in records]

    stmt = insert(Customer).values(parsed)
    stmt = stmt.on_conflict_do_update(
        index_elements=["customer_id"],
        set_={
            "first_name": stmt.excluded.first_name,
            "last_name": stmt.excluded.last_name,
            "email": stmt.excluded.email,
            "phone": stmt.excluded.phone,
            "address": stmt.excluded.address,
            "date_of_birth": stmt.excluded.date_of_birth,
            "account_balance": stmt.excluded.account_balance,
            "created_at": stmt.excluded.created_at,
        },
    )

    db.execute(stmt)
    db.commit()
    return len(parsed)
