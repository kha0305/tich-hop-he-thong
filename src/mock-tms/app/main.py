import logging
import os
import secrets
import threading
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.consumer import arm_fail_next, start_consumer_thread
from app.db import check_db_health, create_shipment_idempotent, fetch_shipment_by_order, utc_now_iso

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


class FailNextRequest(BaseModel):
    attempts: int = 4


class ShipmentRequest(BaseModel):
    order_id: str
    store_id: str
    customer_id: str
    event_id: str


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


app = FastAPI(title="ABC Retail Mock TMS System API", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health(request: Request):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    try:
        check_db_health()
    except Exception:
        return error_response(503, "DB_UNAVAILABLE", "Không thể kết nối tms_db.", trace_id)
    return {"status": "ok", "service": "mock-tms", "timestamp": utc_now_iso()}


@app.get("/api/v1/tms/shipments/{order_id}")
def get_shipment(
    order_id: str,
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    if not verify_internal_key(x_api_key):
        return error_response(403, "INTERNAL_AUTH_FAILED", "Thiếu hoặc sai X-API-Key.", trace_id)
    shipment = fetch_shipment_by_order(order_id)
    if not shipment:
        return error_response(404, "RESOURCE_NOT_FOUND", f"Không tìm thấy vận đơn cho {order_id}.", trace_id)
    return shipment


@app.post("/api/v1/tms/shipments", status_code=201)
def create_shipment(
    payload: ShipmentRequest,
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    if not verify_internal_key(x_api_key):
        return error_response(403, "INTERNAL_AUTH_FAILED", "Thiếu hoặc sai X-API-Key.", trace_id)
    return create_shipment_idempotent(
        payload.order_id,
        payload.store_id,
        payload.customer_id,
        payload.event_id,
    )


@app.post("/api/v1/tms/test/fail-next")
def trigger_fail_next(
    payload: FailNextRequest,
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    if os.environ.get("ALLOW_TEST_ENDPOINTS", "false").lower() != "true":
        return error_response(403, "TEST_ENDPOINTS_DISABLED", "Chức năng test đang tắt.", trace_id)
    if not verify_internal_key(x_api_key):
        return error_response(403, "INTERNAL_AUTH_FAILED", "Thiếu hoặc sai X-API-Key.", trace_id)
    return {"armed_attempts": arm_fail_next(payload.attempts)}
