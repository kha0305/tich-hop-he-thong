import os
import uuid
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


def fetch_shipment_by_order(identifier: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT shipment_id, order_id, store_id, customer_id, carrier, status, created_at
                FROM shipments WHERE order_id = %s OR shipment_id = %s
                """,
                (identifier, identifier),
            )
            row = cur.fetchone()
    if not row:
        return None
    row["created_at"] = row["created_at"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return row


def cancel_shipment_idempotent(order_id: str, event_id: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tms_processed_events (event_id, order_id) VALUES (%s, %s) ON CONFLICT (event_id) DO NOTHING",
                (event_id, order_id),
            )
            if cur.rowcount == 0:
                conn.commit()
                return {"order_id": order_id, "cancelled": False}
            cur.execute(
                "UPDATE shipments SET status = 'CANCELLED' WHERE order_id = %s AND status != 'CANCELLED' RETURNING shipment_id, status",
                (order_id,),
            )
            row = cur.fetchone()
        conn.commit()
    return {"order_id": order_id, "cancelled": bool(row), "shipment_id": row["shipment_id"] if row else None}


def create_shipment_idempotent(order_id: str, store_id: str, customer_id: str, event_id: str) -> dict:
    shipment_id = f"SHP-{uuid.uuid4().hex[:10].upper()}"
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO shipments (shipment_id, order_id, store_id, customer_id, event_id)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (order_id) DO NOTHING
                RETURNING shipment_id, order_id, store_id, customer_id, carrier, status, created_at
                """,
                (shipment_id, order_id, store_id, customer_id, event_id),
            )
            row = cur.fetchone()
            if not row:
                cur.execute(
                    """
                    SELECT shipment_id, order_id, store_id, customer_id, carrier, status, created_at
                    FROM shipments WHERE order_id = %s
                    """,
                    (order_id,),
                )
                row = cur.fetchone()
        conn.commit()
    row["created_at"] = row["created_at"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return row
