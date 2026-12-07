import logging
import os
import secrets
import threading
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse

from app.consumer import start_consumer_thread
from app.db import check_db_health, fetch_stock_by_sku, utc_now_iso

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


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
