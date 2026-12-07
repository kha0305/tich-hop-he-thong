import logging
import os
import secrets
import threading
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.consumer import start_consumer_thread
from app.db import (
    check_db_health,
    fetch_reservations_by_order,
    fetch_stock_by_sku,
    release_stock_for_order,
    reserve_stock_atomic,
    utc_now_iso,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


class ReserveItem(BaseModel):
    sku: str = Field(min_length=1)
    quantity: int = Field(ge=1)


class ReserveRequest(BaseModel):
    order_id: str = Field(min_length=1)
    items: list[ReserveItem] = Field(min_length=1)


class ReleaseRequest(BaseModel):
    order_id: str = Field(min_length=1)


def error_response(status_code: int, error_code: str, message: str, trace_id: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error_code": error_code,
            "message": message,
            "timestamp": utc_now_iso(),
            "trace_id": trace_id,
        },
    )


def verify_internal_key(api_key: str | None) -> bool:
    expected = os.environ.get("INTERNAL_API_KEY", "")
    if not expected or not api_key:
        return False
    return secrets.compare_digest(api_key, expected)


@asynccontextmanager
async def lifespan(app: FastAPI):
    stop_event = threading.Event()
    enabled = os.environ.get("ENABLE_CONSUMER", "true").lower() == "true"
    thread = start_consumer_thread(stop_event) if enabled else None
    yield
    stop_event.set()
    if thread:
        thread.join(timeout=3)


app = FastAPI(title="ABC Retail Mock WMS System API", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health(request: Request):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    try:
        check_db_health()
    except Exception:
        return error_response(503, "DB_UNAVAILABLE", "Không thể kết nối wms_db.", trace_id)
    return {"status": "ok", "service": "mock-wms", "timestamp": utc_now_iso()}


@app.get("/api/v1/wms/inventory/{sku}")
def get_inventory(
    sku: str,
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    if not verify_internal_key(x_api_key):
        return error_response(403, "INTERNAL_AUTH_FAILED", "Thiếu hoặc sai X-API-Key.", trace_id)
    stock = fetch_stock_by_sku(sku)
    if not stock:
        return error_response(404, "RESOURCE_NOT_FOUND", f"Không tìm thấy SKU {sku}.", trace_id)
    return stock


@app.post("/api/v1/wms/inventory/reserve")
def reserve_inventory(
    payload: ReserveRequest,
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    if not verify_internal_key(x_api_key):
        return error_response(403, "INTERNAL_AUTH_FAILED", "Thiếu hoặc sai X-API-Key.", trace_id)
    status, bad_sku = reserve_stock_atomic(payload.order_id, [item.model_dump() for item in payload.items])
    if status == "NOT_FOUND":
        return error_response(404, "RESOURCE_NOT_FOUND", f"Không tìm thấy SKU {bad_sku}.", trace_id)
    if status == "INSUFFICIENT_STOCK":
        return error_response(409, "INSUFFICIENT_STOCK", f"Sản phẩm {bad_sku} không đủ tồn kho.", trace_id)
    return {"reserved": True, "order_id": payload.order_id}


@app.post("/api/v1/wms/inventory/release")
def release_inventory(
    payload: ReleaseRequest,
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    if not verify_internal_key(x_api_key):
        return error_response(403, "INTERNAL_AUTH_FAILED", "Thiếu hoặc sai X-API-Key.", trace_id)
    return {"released": release_stock_for_order(payload.order_id), "order_id": payload.order_id}


@app.get("/api/v1/wms/reservations/{order_id}")
def get_reservations(
    order_id: str,
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    if not verify_internal_key(x_api_key):
        return error_response(403, "INTERNAL_AUTH_FAILED", "Thiếu hoặc sai X-API-Key.", trace_id)
    return {"order_id": order_id, "reservations": fetch_reservations_by_order(order_id)}
