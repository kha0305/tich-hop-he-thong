import concurrent.futures
import json
import os
import time
from datetime import datetime, timezone
from typing import Any
from urllib.parse import quote

import httpx

DOCKER_SOCK = "/var/run/docker.sock"
ALLOWED_TOGGLE_CONTAINER = "abc-mock-tms"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _cfg(key: str, default: str = "") -> str:
    return os.environ.get(key, default)


def _docker_client() -> httpx.Client:
    return httpx.Client(transport=httpx.HTTPTransport(uds=DOCKER_SOCK), timeout=2.0)


def get_docker_containers() -> list[dict[str, Any]]:
    if not os.path.exists(DOCKER_SOCK):
        return []
    filters = quote(json.dumps({"name": ["abc-"]}))
    try:
        with _docker_client() as client:
            resp = client.get(f"http://docker/containers/json?all=true&filters={filters}")
        if resp.status_code != 200:
            return []
        return [
            {"name": (c.get("Names") or ["unknown"])[0].lstrip("/"), "state": c.get("State", ""), "status": c.get("Status", "")}
            for c in resp.json()
        ]
    except httpx.HTTPError:
        return []


def toggle_tms_container(action: str) -> dict[str, Any]:
    if action not in ("start", "stop"):
        raise ValueError("Hành động container không hợp lệ.")
    if not os.path.exists(DOCKER_SOCK):
        return {"ok": False, "message": "Không tìm thấy Docker Socket."}
    with _docker_client() as client:
        resp = client.post(f"http://docker/containers/{ALLOWED_TOGGLE_CONTAINER}/{action}", timeout=10.0)
    return {"ok": resp.status_code in (204, 304), "container": ALLOWED_TOGGLE_CONTAINER, "action": action, "status_code": resp.status_code}


def _probe_health(name: str, url: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    try:
        resp = httpx.get(url, timeout=1.5)
        ms = round((time.perf_counter() - t0) * 1000, 1)
        return {"service": name, "online": resp.status_code == 200, "status_code": resp.status_code, "latency_ms": ms}
    except httpx.HTTPError:
        return {"service": name, "online": False, "status_code": 0, "latency_ms": None}


def check_services_health() -> list[dict[str, Any]]:
    targets = [
        ("kong-gateway", f"{_cfg('GATEWAY_URL', 'http://kong-gateway:8000')}/health"),
        ("integration-service", f"{_cfg('INTEGRATION_URL', 'http://integration-service:4000')}/health"),
        ("mock-wms", f"{_cfg('WMS_URL', 'http://mock-wms:8001')}/health"),
        ("mock-crm", f"{_cfg('CRM_URL', 'http://mock-crm:8002')}/health"),
        ("mock-tms", f"{_cfg('TMS_URL', 'http://mock-tms:8003')}/health"),
        ("ai-service", f"{_cfg('AI_SERVICE_URL', 'http://ai-service:8004')}/health"),
    ]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        return list(pool.map(lambda item: _probe_health(item[0], item[1]), targets))


def _rmq_auth() -> tuple[str, str]:
    return _cfg("RABBITMQ_USER", "guest"), _cfg("RABBITMQ_PASS", "")


def get_rabbitmq_queues() -> list[dict[str, Any]]:
    api = _cfg("RABBITMQ_API", "http://rabbitmq:15672/api").rstrip("/")
    try:
        resp = httpx.get(f"{api}/queues", auth=_rmq_auth(), timeout=2.0)
        if resp.status_code != 200:
            return []
        return [
            {
                "name": q.get("name", ""),
                "ready": q.get("messages_ready", 0),
                "unacked": q.get("messages_unacknowledged", 0),
                "total": q.get("messages", 0),
                "is_dlq": "dlq" in q.get("name", ""),
            }
            for q in sorted(resp.json(), key=lambda x: x.get("name", ""))
        ]
    except httpx.HTTPError:
        return []


def peek_dlq_messages(queue: str = "q.dlq.orders", count: int = 5) -> list[dict[str, Any]]:
    api = _cfg("RABBITMQ_API", "http://rabbitmq:15672/api").rstrip("/")
    body = {"count": count, "ackmode": "ack_requeue_true", "encoding": "auto"}
    try:
        resp = httpx.post(f"{api}/queues/%2F/{quote(queue, safe='')}/get", json=body, auth=_rmq_auth(), timeout=2.0)
        if resp.status_code != 200:
            return []
        return [{"payload": m.get("payload", ""), "properties": m.get("properties", {}), "routing_key": m.get("routing_key", "")} for m in resp.json()]
    except httpx.HTTPError:
        return []


def get_gateway_token() -> str:
    url = f"{_cfg('GATEWAY_URL', 'http://kong-gateway:8000')}/api/v1/auth/token"
    payload = {"client_id": _cfg("AUTH_CLIENT_ID", "ecommerce-web-01"), "client_secret": _cfg("AUTH_CLIENT_SECRET", "")}
    resp = httpx.post(url, json=payload, timeout=2.0)
    resp.raise_for_status()
    return resp.json()["access_token"]


def _safe_get_json(url: str, headers: dict[str, str]) -> dict[str, Any]:
    try:
        resp = httpx.get(url, headers=headers, timeout=1.5)
        return resp.json() if resp.status_code == 200 else {}
    except httpx.HTTPError:
        return {}


def get_business_metrics() -> dict[str, Any]:
    internal_hdrs = {"X-API-Key": _cfg("INTERNAL_API_KEY", "")}
    stats = _safe_get_json(f"{_cfg('INTEGRATION_URL', 'http://integration-service:4000')}/api/v1/orders/stats", {})
    sku_a = _safe_get_json(f"{_cfg('WMS_URL', 'http://mock-wms:8001')}/api/v1/wms/inventory/SKU-ITEM-A", internal_hdrs)
    sku_123 = _safe_get_json(f"{_cfg('WMS_URL', 'http://mock-wms:8001')}/api/v1/wms/inventory/SKU123", internal_hdrs)
    cust = _safe_get_json(f"{_cfg('CRM_URL', 'http://mock-crm:8002')}/api/v1/crm/customers/CUST-8899", internal_hdrs)
    return {
        "orders": stats or {"total": 0, "by_status": {"ACCEPTED": 0, "CONFIRMED": 0, "FAILED": 0}, "per_minute": []},
        "sku_a": sku_a.get("available_quantity"),
        "sku_123": sku_123.get("available_quantity"),
        "customer_points": cust.get("points_balance"),
    }


def collect_snapshot() -> dict[str, Any]:
    queues = get_rabbitmq_queues()
    dlq_count = sum(q["total"] for q in queues if q["is_dlq"])
    return {
        "timestamp": utc_now_iso(),
        "containers": get_docker_containers(),
        "services": check_services_health(),
        "queues": queues,
        "dlq_count": dlq_count,
        "metrics": get_business_metrics(),
    }


def run_create_order() -> dict[str, Any]:
    token = get_gateway_token()
    gateway = _cfg("GATEWAY_URL", "http://kong-gateway:8000")
    hdrs = {"Authorization": f"Bearer {token}"}
    order_id = f"ORD-CEO-{int(time.time() * 1000) % 1000000}"
    body = {
        "order_id": order_id,
        "customer_id": "CUST-8899",
        "store_id": "STORE-015",
        "items": [{"sku": "SKU-ITEM-A", "quantity": 1, "unit_price": 150000}],
        "total_amount": 150000,
        "payment_status": "PAID",
    }
    resp = httpx.post(f"{gateway}/api/v1/orders", json=body, headers=hdrs, timeout=3.0)
    data = resp.json()
    if resp.status_code == 202:
        time.sleep(0.8)
        detail = _safe_get_json(f"{gateway}/api/v1/orders/{order_id}", hdrs)
        if detail:
            data["live_status"] = detail.get("status")
    return {"status_code": resp.status_code, "order": data}


def run_spam_stock(count: int = 50) -> dict[str, Any]:
    token = get_gateway_token()
    url = f"{_cfg('GATEWAY_URL', 'http://kong-gateway:8000')}/api/v1/products/SKU-ITEM-A/stock"
    hdrs = {"Authorization": f"Bearer {token}"}
    total = max(1, min(count, 100))

    def _hit(_: int) -> int:
        try:
            return httpx.get(url, headers=hdrs, timeout=2.0).status_code
        except httpx.HTTPError:
            return 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        codes = list(pool.map(_hit, range(total)))
    return {
        "total": total,
        "ok_200": codes.count(200),
        "rate_limited_429": codes.count(429),
        "other": len([c for c in codes if c not in (200, 429)]),
    }


def run_trigger_dlq() -> dict[str, Any]:
    tms_url = _cfg("TMS_URL", "http://mock-tms:8003")
    resp = httpx.post(
        f"{tms_url}/api/v1/tms/test/fail-next",
        json={"attempts": 4},
        headers={"X-API-Key": _cfg("INTERNAL_API_KEY", "")},
        timeout=2.0,
    )
    if resp.status_code != 200:
        return {"ok": False, "status_code": resp.status_code, "detail": resp.json()}
    order_res = run_create_order()
    time.sleep(0.5)
    return {"ok": True, "armed": resp.json(), "order": order_res}


def run_ai_convert(fmt: str, payload: Any) -> dict[str, Any]:
    token = get_gateway_token()
    url = f"{_cfg('GATEWAY_URL', 'http://kong-gateway:8000')}/api/v1/ai/map-pos"
    resp = httpx.post(url, json={"format": fmt, "payload": payload}, headers={"Authorization": f"Bearer {token}"}, timeout=12.0)
    return {"status_code": resp.status_code, "result": resp.json()}
