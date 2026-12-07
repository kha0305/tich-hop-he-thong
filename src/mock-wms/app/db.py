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


def _reserve_one_sku(cur, order_id: str, sku: str, qty: int) -> str | None:
    cur.execute("SELECT 1 FROM inventory WHERE sku = %s", (sku,))
    if not cur.fetchone():
        return "NOT_FOUND"
    cur.execute(
        "UPDATE inventory SET available_quantity = available_quantity - %s, "
        "reserved_quantity = reserved_quantity + %s, updated_at = NOW() "
        "WHERE sku = %s AND available_quantity >= %s",
        (qty, qty, sku, qty),
    )
    if cur.rowcount == 0:
        return "INSUFFICIENT_STOCK"
    cur.execute(
        "INSERT INTO wms_reservations (order_id, sku, quantity, status) VALUES (%s, %s, %s, 'RESERVED') "
        "ON CONFLICT (order_id, sku) DO NOTHING",
        (order_id, sku, qty),
    )
    return None


def reserve_stock_atomic(order_id: str, items: list[dict]) -> tuple[str, str | None]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM wms_reservations WHERE order_id = %s AND status IN ('RESERVED', 'CONFIRMED')", (order_id,))
            if cur.fetchone():
                return "RESERVED", None
            for item in sorted(items, key=lambda row: row["sku"]):
                err = _reserve_one_sku(cur, order_id, item["sku"], int(item["quantity"]))
                if err:
                    conn.rollback()
                    return err, item["sku"]
        conn.commit()
    return "RESERVED", None


def release_stock_for_order(order_id: str) -> int:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE wms_reservations SET status = 'RELEASED', updated_at = NOW() "
                "WHERE order_id = %s AND status = 'RESERVED' RETURNING sku, quantity",
                (order_id,),
            )
            rows = cur.fetchall()
            for row in rows:
                cur.execute(
                    "UPDATE inventory SET available_quantity = available_quantity + %s, "
                    "reserved_quantity = GREATEST(0, reserved_quantity - %s), updated_at = NOW() WHERE sku = %s",
                    (row["quantity"], row["quantity"], row["sku"]),
                )
        conn.commit()
    return len(rows)


def fetch_reservations_by_order(order_id: str) -> list[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT order_id, sku, quantity, status, created_at, updated_at "
                "FROM wms_reservations WHERE order_id = %s ORDER BY id",
                (order_id,),
            )
            rows = cur.fetchall()
    for row in rows:
        row["created_at"] = row["created_at"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        row["updated_at"] = row["updated_at"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return rows


def _confirm_or_deduct(cur, order_id: str, items: list[dict]) -> None:
    cur.execute(
        "UPDATE wms_reservations SET status = 'CONFIRMED', updated_at = NOW() "
        "WHERE order_id = %s AND status = 'RESERVED' RETURNING sku, quantity",
        (order_id,),
    )
    reserved = cur.fetchall()
    if reserved:
        for row in reserved:
            cur.execute(
                "UPDATE inventory SET reserved_quantity = GREATEST(0, reserved_quantity - %s), "
                "updated_at = NOW() WHERE sku = %s",
                (row["quantity"], row["sku"]),
            )
        return
    for item in sorted(items, key=lambda row: row["sku"]):
        cur.execute(
            "UPDATE inventory SET available_quantity = available_quantity - %s, updated_at = NOW() "
            "WHERE sku = %s AND available_quantity >= %s",
            (int(item["quantity"]), item["sku"], int(item["quantity"])),
        )
        if cur.rowcount == 0:
            raise ValueError(f"Insufficient stock for SKU {item['sku']}")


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
            _confirm_or_deduct(cur, order_id, items)
        conn.commit()
    return True
