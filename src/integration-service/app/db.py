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


def find_order_by_idempotency(idempotency_key: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT order_id, status, correlation_id, created_at FROM orders WHERE idempotency_key = %s",
                (idempotency_key,),
            )
            row = cur.fetchone()
    if not row:
        return None
    row["created_at"] = row["created_at"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return row


def save_order(order: dict) -> dict:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO orders (
                    order_id, customer_id, store_id, channel, total_amount,
                    payment_status, status, idempotency_key, correlation_id
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING order_id, status, correlation_id, created_at
                """,
                (
                    order["order_id"],
                    order["customer_id"],
                    order["store_id"],
                    order["channel"],
                    order["total_amount"],
                    order["payment_status"],
                    "ACCEPTED",
                    order["idempotency_key"],
                    order["correlation_id"],
                ),
            )
            saved = cur.fetchone()
            for item in order["items"]:
                cur.execute(
                    """
                    INSERT INTO order_items (order_id, sku, quantity, unit_price)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (order["order_id"], item["sku"], item["quantity"], item["unit_price"]),
                )
        conn.commit()
    saved["created_at"] = saved["created_at"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return saved


def get_order_by_id(order_id: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT order_id, customer_id, store_id, channel, total_amount,
                       payment_status, status, correlation_id, created_at
                FROM orders WHERE order_id = %s
                """,
                (order_id,),
            )
            order = cur.fetchone()
            if not order:
                return None
            cur.execute(
                "SELECT sku, quantity, unit_price FROM order_items WHERE order_id = %s ORDER BY id",
                (order_id,),
            )
            order["items"] = cur.fetchall()
    order["created_at"] = order["created_at"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return order
