import logging
import os
import secrets
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from typing import Literal

import httpx
import jwt
from fastapi import FastAPI, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.broker import publish_order_created
from app.db import check_db_health, find_order_by_idempotency, get_order_by_id, save_order, utc_now_iso

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("integration-service")


class AuthTokenRequest(BaseModel):
    client_id: str
    client_secret: str


class OrderItemRequest(BaseModel):
    sku: str = Field(min_length=1)
    quantity: int = Field(ge=1)
    unit_price: int = Field(ge=0)


class CreateOrderRequest(BaseModel):
    order_id: str | None = None
    customer_id: str = Field(min_length=1)
    store_id: str = Field(min_length=1)
    channel: Literal["ECOMMERCE", "POS", "MOBILE"] = "ECOMMERCE"
    items: list[OrderItemRequest] = Field(min_length=1)
    total_amount: int = Field(ge=0)
    payment_status: Literal["PAID", "PENDING"]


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


def get_trace_id(request: Request) -> str:
    return request.headers.get("X-Correlation-ID") or str(uuid.uuid4())


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http_client = httpx.Client(timeout=1.5)
    yield
    app.state.http_client.close()


app = FastAPI(title="ABC Retail Integration Service", version="1.0.0", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return error_response(400, "VALIDATION_ERROR", "Dữ liệu đầu vào không hợp lệ.", get_trace_id(request))


def fetch_wms_stock(client: httpx.Client, sku: str, trace_id: str) -> tuple[int, dict | None]:
    wms_url = os.environ.get("WMS_BASE_URL", "http://mock-wms:8001")
    api_key = os.environ.get("INTERNAL_API_KEY", "")
    headers = {"X-API-Key": api_key, "X-Correlation-ID": trace_id}
    resp = client.get(f"{wms_url}/api/v1/wms/inventory/{sku}", headers=headers)
    if resp.status_code == 200:
        return 200, resp.json()
    return resp.status_code, None


@app.get("/health")
def health(request: Request):
    trace_id = get_trace_id(request)
    try:
        check_db_health()
    except Exception:
        return error_response(503, "DB_UNAVAILABLE", "Không thể kết nối order_db.", trace_id)
    return {"status": "ok", "service": "integration-service", "timestamp": utc_now_iso()}


@app.post("/api/v1/auth/token")
def issue_token(payload: AuthTokenRequest, request: Request):
    trace_id = get_trace_id(request)
    expected_id = os.environ.get("AUTH_CLIENT_ID", "")
    expected_secret = os.environ.get("AUTH_CLIENT_SECRET", "")
    jwt_secret = os.environ.get("JWT_SECRET", "")
    if (
        not expected_id
        or not expected_secret
        or not jwt_secret
        or not secrets.compare_digest(payload.client_id, expected_id)
        or not secrets.compare_digest(payload.client_secret, expected_secret)
    ):
        return error_response(401, "AUTH_INVALID_CREDENTIALS", "Sai client_id hoặc client_secret.", trace_id)
    now = datetime.now(timezone.utc)
    claims = {
        "iss": "abc-retail-client",
        "sub": payload.client_id,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=3600)).timestamp()),
    }
    token = jwt.encode(claims, jwt_secret, algorithm="HS256")
    return {"access_token": token, "token_type": "Bearer", "expires_in": 3600}


@app.get("/api/v1/products/{sku}/stock")
def get_product_stock(sku: str, request: Request):
    trace_id = get_trace_id(request)
    try:
        status, stock = fetch_wms_stock(request.app.state.http_client, sku, trace_id)
    except httpx.HTTPError:
        return error_response(503, "UPSTREAM_UNAVAILABLE", "Không thể kết nối Mock WMS.", trace_id)
    if status == 404 or not stock:
        return error_response(404, "RESOURCE_NOT_FOUND", f"Không tìm thấy sản phẩm {sku}.", trace_id)
    if status != 200:
        return error_response(503, "UPSTREAM_UNAVAILABLE", "Mock WMS trả về lỗi.", trace_id)
    return stock


def check_items_in_stock(client: httpx.Client, items: list[OrderItemRequest], trace_id: str) -> JSONResponse | None:
    for item in items:
        try:
            status, stock = fetch_wms_stock(client, item.sku, trace_id)
        except httpx.HTTPError:
            return error_response(503, "UPSTREAM_UNAVAILABLE", "Không thể kiểm tra tồn kho tại WMS.", trace_id)
        if status == 404 or not stock:
            return error_response(404, "RESOURCE_NOT_FOUND", f"Không tìm thấy SKU {item.sku}.", trace_id)
        if int(stock["available_quantity"]) < item.quantity:
            return error_response(409, "INSUFFICIENT_STOCK", f"Sản phẩm {item.sku} không đủ tồn kho.", trace_id)
    return None


@app.post("/api/v1/orders", status_code=202)
def create_order(
    payload: CreateOrderRequest,
    request: Request,
    idempotency_header: str | None = Header(default=None, alias="Idempotency-Key"),
):
    trace_id = get_trace_id(request)
    order_id = payload.order_id or f"ORD-{uuid.uuid4().hex[:10].upper()}"
    idem_key = idempotency_header or order_id
    existing = find_order_by_idempotency(idem_key)
    if existing:
        return {
            "order_id": existing["order_id"],
            "status": existing["status"],
            "message": "Đơn hàng đã được tiếp nhận trước đó (idempotent).",
            "trace_id": existing["correlation_id"],
            "accepted_at": existing["created_at"],
        }
    stock_error = check_items_in_stock(request.app.state.http_client, payload.items, trace_id)
    if stock_error:
        return stock_error
    order_data = {
        "order_id": order_id,
        "customer_id": payload.customer_id,
        "store_id": payload.store_id,
        "channel": payload.channel,
        "items": [item.model_dump() for item in payload.items],
        "total_amount": payload.total_amount,
        "payment_status": payload.payment_status,
        "idempotency_key": idem_key,
        "correlation_id": trace_id,
    }
    saved = save_order(order_data)
    try:
        publish_order_created(
            {
                "order_id": order_id,
                "customer_id": payload.customer_id,
                "store_id": payload.store_id,
                "items": order_data["items"],
                "total_amount": payload.total_amount,
                "payment_status": payload.payment_status,
            },
            correlation_id=trace_id,
            idempotency_key=idem_key,
        )
    except Exception as exc:
        logger.error("Failed to publish order.created trace_id=%s err=%s", trace_id, exc)
        return error_response(503, "BROKER_UNAVAILABLE", "Không thể đẩy sự kiện đơn hàng lên RabbitMQ.", trace_id)
    return {
        "order_id": saved["order_id"],
        "status": saved["status"],
        "message": "Đơn hàng đã được tiếp nhận và đẩy vào hàng đợi xử lý bất đồng bộ.",
        "trace_id": trace_id,
        "accepted_at": saved["created_at"],
    }


@app.get("/api/v1/orders/{order_id}")
def get_order(order_id: str, request: Request):
    trace_id = get_trace_id(request)
    order = get_order_by_id(order_id)
    if not order:
        return error_response(404, "RESOURCE_NOT_FOUND", f"Không tìm thấy đơn hàng {order_id}.", trace_id)
    return order
