import os
from datetime import datetime, timezone

import psycopg
from psycopg.rows import dict_row


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get_connection() -> psycopg.Connection:
    dsn = os.environ["DATABASE_URL"]
    return psycopg.connect(dsn, row_factory=dict_row, connect_timeout=3)


def check_db_health() -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
    return True


def fetch_stock_by_sku(sku: str) -> dict | None:
    query = """
        SELECT sku, product_name, unit_price, available_quantity, reserved_quantity, updated_at
        FROM inventory
        WHERE sku = %s
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (sku,))
            row = cur.fetchone()
    if not row:
        return None
    row["in_stock"] = row["available_quantity"] > 0
    row["updated_at"] = row["updated_at"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return row


def deduct_inventory_idempotent(event_id: str, order_id: str, items: list[dict]) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO wms_processed_events (event_id, order_id) VALUES (%s, %s) ON CONFLICT (event_id) DO NOTHING",
                (event_id, order_id),
            )
            if cur.rowcount == 0:
                conn.commit()
                return False
            for item in items:
                cur.execute(
                    """
                    UPDATE inventory
                    SET available_quantity = available_quantity - %s,
                        updated_at = NOW()
                    WHERE sku = %s AND available_quantity >= %s
                    """,
                    (int(item["quantity"]), item["sku"], int(item["quantity"])),
                )
                if cur.rowcount == 0:
                    raise ValueError(f"Insufficient stock for SKU {item['sku']}")
        conn.commit()
    return True
