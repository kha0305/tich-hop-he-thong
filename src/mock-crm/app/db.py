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


def fetch_customer_by_id(customer_id: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT customer_id, full_name, phone, points_balance, updated_at FROM customers WHERE customer_id = %s",
                (customer_id,),
            )
            row = cur.fetchone()
    if not row:
        return None
    row["updated_at"] = row["updated_at"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return row


def reverse_points_idempotent(order_id: str, event_id: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO crm_processed_events (event_id, order_id) VALUES (%s, %s) ON CONFLICT (event_id) DO NOTHING",
                (event_id, order_id),
            )
            if cur.rowcount == 0:
                conn.commit()
                return {"order_id": order_id, "reversed": False}
            cur.execute("SELECT customer_id, points_delta FROM point_transactions WHERE order_id = %s AND points_delta > 0 LIMIT 1", (order_id,))
            tx = cur.fetchone()
            if not tx:
                conn.commit()
                return {"order_id": order_id, "reversed": False}
            cur.execute(
                "INSERT INTO point_transactions (customer_id, order_id, points_delta, event_id) VALUES (%s, %s, %s, %s) ON CONFLICT (event_id) DO NOTHING",
                (tx["customer_id"], order_id, -tx["points_delta"], event_id),
            )
            cur.execute(
                "UPDATE customers SET points_balance = GREATEST(0, points_balance - %s), updated_at = NOW() WHERE customer_id = %s RETURNING points_balance",
                (tx["points_delta"], tx["customer_id"]),
            )
            updated = cur.fetchone()
        conn.commit()
    return {"order_id": order_id, "customer_id": tx["customer_id"], "points_balance": updated["points_balance"], "reversed": True}


def add_points_idempotent(customer_id: str, order_id: str, points_delta: int, event_id: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT customer_id, points_balance FROM customers WHERE customer_id = %s", (customer_id,))
            customer = cur.fetchone()
            if not customer:
                return None
            cur.execute(
                """
                INSERT INTO point_transactions (customer_id, order_id, points_delta, event_id)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (event_id) DO NOTHING
                """,
                (customer_id, order_id, points_delta, event_id),
            )
            if cur.rowcount == 0:
                conn.commit()
                return {"customer_id": customer_id, "points_balance": customer["points_balance"], "applied": False}
            cur.execute(
                """
                UPDATE customers
                SET points_balance = points_balance + %s, updated_at = NOW()
                WHERE customer_id = %s
                RETURNING points_balance
                """,
                (points_delta, customer_id),
            )
            updated = cur.fetchone()
        conn.commit()
    return {"customer_id": customer_id, "points_balance": updated["points_balance"], "applied": True}
