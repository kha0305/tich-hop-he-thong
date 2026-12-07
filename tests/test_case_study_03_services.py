import os
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
import jwt
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]


def ensure_driver_stubs() -> None:
    if "psycopg" not in sys.modules:
        psycopg_mod = types.ModuleType("psycopg")
        psycopg_mod.Connection = object
        psycopg_mod.connect = lambda *args, **kwargs: None
        rows_mod = types.ModuleType("psycopg.rows")
        rows_mod.dict_row = object()
        sys.modules["psycopg"] = psycopg_mod
        sys.modules["psycopg.rows"] = rows_mod
    if "pika" not in sys.modules:
        pika_mod = types.ModuleType("pika")
        pika_mod.URLParameters = lambda url: url
        pika_mod.BasicProperties = lambda **kwargs: kwargs
        adapters_mod = types.ModuleType("pika.adapters")
        blocking_mod = types.ModuleType("pika.adapters.blocking_connection")
        blocking_mod.BlockingChannel = object
        sys.modules["pika"] = pika_mod
        sys.modules["pika.adapters"] = adapters_mod
        sys.modules["pika.adapters.blocking_connection"] = blocking_mod


def load_service_module(service_dir: str):
    ensure_driver_stubs()
    for name in list(sys.modules):
        if name == "app" or name.startswith("app."):
            del sys.modules[name]
    service_path = str(ROOT / "src" / service_dir)
    if service_path in sys.path:
        sys.path.remove(service_path)
    sys.path.insert(0, service_path)
    import app.main as main_mod
    return main_mod


class MockServicesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.env_patch = patch.dict(
            os.environ,
            {
                "DATABASE_URL": "postgresql://user:pass@localhost:5432/db",
                "RABBITMQ_URL": "amqp://guest:guest@localhost:5672/",
                "INTERNAL_API_KEY": "test-internal-key",
                "JWT_SECRET": "test-jwt-secret-32-chars-minimum!",
                "AUTH_CLIENT_ID": "ecommerce-web-01",
                "AUTH_CLIENT_SECRET": "test-client-secret",
                "ENABLE_CONSUMER": "false",
            },
        )
        self.env_patch.start()

    def tearDown(self) -> None:
        self.env_patch.stop()

    def test_mock_wms_health_and_auth(self) -> None:
        wms_main = load_service_module("mock-wms")
        with (
            patch.object(wms_main, "check_db_health", return_value=True),
            patch.object(
                wms_main,
                "fetch_stock_by_sku",
                return_value={"sku": "SKU-ITEM-A", "available_quantity": 100, "in_stock": True},
            ),
            TestClient(wms_main.app) as client,
        ):
            self.assertEqual(client.get("/health").status_code, 200)
            forbidden = client.get("/api/v1/wms/inventory/SKU-ITEM-A")
            self.assertEqual(forbidden.status_code, 403)
            self.assertEqual(
                set(forbidden.json().keys()),
                {"error_code", "message", "timestamp", "trace_id"},
            )
            ok = client.get("/api/v1/wms/inventory/SKU-ITEM-A", headers={"X-API-Key": "test-internal-key"})
            self.assertEqual(ok.status_code, 200)
            self.assertEqual(ok.json()["available_quantity"], 100)

    def test_mock_wms_reserve_release_and_reservations(self) -> None:
        wms_main = load_service_module("mock-wms")
        with (
            patch.object(wms_main, "reserve_stock_atomic", side_effect=[("RESERVED", None), ("INSUFFICIENT_STOCK", "SKU-ITEM-A"), ("NOT_FOUND", "SKU-404")]),
            patch.object(wms_main, "release_stock_for_order", return_value=1),
            patch.object(wms_main, "fetch_reservations_by_order", return_value=[{"sku": "SKU-ITEM-A", "quantity": 2, "status": "RESERVED"}]),
            TestClient(wms_main.app) as client,
        ):
            headers = {"X-API-Key": "test-internal-key"}
            body = {"order_id": "ORD-1", "items": [{"sku": "SKU-ITEM-A", "quantity": 2}]}
            self.assertEqual(client.post("/api/v1/wms/inventory/reserve", json=body, headers=headers).status_code, 200)
            conflict = client.post("/api/v1/wms/inventory/reserve", json=body, headers=headers)
            self.assertEqual(conflict.status_code, 409)
            self.assertEqual(conflict.json()["error_code"], "INSUFFICIENT_STOCK")
            self.assertEqual(client.post("/api/v1/wms/inventory/reserve", json=body, headers=headers).status_code, 404)
            released = client.post("/api/v1/wms/inventory/release", json={"order_id": "ORD-1"}, headers=headers)
            self.assertEqual(released.json()["released"], 1)
            resv = client.get("/api/v1/wms/reservations/ORD-1", headers=headers)
            self.assertEqual(len(resv.json()["reservations"]), 1)

    def test_mock_crm_points_update(self) -> None:
        crm_main = load_service_module("mock-crm")
        with (
            patch.object(
                crm_main,
                "fetch_customer_by_id",
                return_value={"customer_id": "CUST-8899", "full_name": "Nguyễn Văn An", "points_balance": 100},
            ),
            patch.object(
                crm_main,
                "add_points_idempotent",
                return_value={"customer_id": "CUST-8899", "points_balance": 130, "applied": True},
            ),
            TestClient(crm_main.app) as client,
        ):
            cust = client.get("/api/v1/crm/customers/CUST-8899", headers={"X-API-Key": "test-internal-key"})
            self.assertEqual(cust.status_code, 200)
            self.assertEqual(cust.json()["points_balance"], 100)
            res = client.put(
                "/api/v1/crm/customers/CUST-8899/points",
                json={"order_id": "ORD-1", "points_delta": 30, "event_id": "evt-1"},
                headers={"X-API-Key": "test-internal-key"},
            )
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.json()["points_balance"], 130)

    def test_mock_tms_create_shipment(self) -> None:
        tms_main = load_service_module("mock-tms")
        with (
            patch.object(
                tms_main,
                "fetch_shipment_by_order",
                return_value={"shipment_id": "SHP-001", "order_id": "ORD-1", "status": "PENDING_PICKUP"},
            ),
            patch.object(
                tms_main,
                "create_shipment_idempotent",
                return_value={"shipment_id": "SHP-001", "order_id": "ORD-1", "status": "PENDING_PICKUP"},
            ),
            TestClient(tms_main.app) as client,
        ):
            got = client.get("/api/v1/tms/shipments/ORD-1", headers={"X-API-Key": "test-internal-key"})
            self.assertEqual(got.status_code, 200)
            res = client.post(
                "/api/v1/tms/shipments",
                json={"order_id": "ORD-1", "store_id": "STORE-015", "customer_id": "CUST-8899", "event_id": "evt-1"},
                headers={"X-API-Key": "test-internal-key"},
            )
            self.assertEqual(res.status_code, 201)
            self.assertEqual(res.json()["status"], "PENDING_PICKUP")

    def test_integration_service_token_stock_and_order(self) -> None:
        int_main = load_service_module("integration-service")

        def _wms_handler(req: httpx.Request) -> httpx.Response:
            if req.url.path.endswith("/reserve"):
                return httpx.Response(200, json={"reserved": True, "order_id": "ORD-2026-001"})
            if req.url.path.endswith("/release"):
                return httpx.Response(200, json={"released": 1, "order_id": "ORD-2026-001"})
            return httpx.Response(200, json={"sku": "SKU-ITEM-A", "available_quantity": 100, "in_stock": True})

        mock_wms_transport = httpx.MockTransport(_wms_handler)
        with (
            patch.object(int_main, "check_db_health", return_value=True),
            patch.object(int_main, "find_order_by_idempotency", return_value=None),
            patch.object(int_main, "get_order_stats", return_value={"total": 1, "by_status": {"ACCEPTED": 1, "CONFIRMED": 0, "FAILED": 0}, "per_minute": []}),
            patch.object(
                int_main,
                "save_order",
                return_value={
                    "order_id": "ORD-2026-001",
                    "status": "ACCEPTED",
                    "correlation_id": "trace-1",
                    "created_at": "2026-12-07T08:30:00Z",
                },
            ),
            patch.object(int_main, "publish_order_created", return_value="evt-1") as pub_mock,
            TestClient(int_main.app) as client,
        ):
            int_main.app.state.http_client.close()
            int_main.app.state.http_client = httpx.Client(transport=mock_wms_transport, timeout=1.5)

            bad_auth = client.post("/api/v1/auth/token", json={"client_id": "ecommerce-web-01", "client_secret": "wrong"})
            self.assertEqual(bad_auth.status_code, 401)

            good_auth = client.post(
                "/api/v1/auth/token",
                json={"client_id": "ecommerce-web-01", "client_secret": "test-client-secret"},
            )
            self.assertEqual(good_auth.status_code, 200)
            decoded = jwt.decode(
                good_auth.json()["access_token"],
                "test-jwt-secret-32-chars-minimum!",
                algorithms=["HS256"],
            )
            self.assertEqual(decoded["iss"], "abc-retail-client")

            stock_res = client.get("/api/v1/products/SKU-ITEM-A/stock")
            self.assertEqual(stock_res.status_code, 200)
            self.assertEqual(stock_res.json()["available_quantity"], 100)

            bad_order = client.post(
                "/api/v1/orders",
                json={
                    "customer_id": "CUST-8899",
                    "store_id": "STORE-015",
                    "items": [{"sku": "SKU-ITEM-A", "quantity": 0, "unit_price": 150000}],
                    "total_amount": 0,
                    "payment_status": "PAID",
                },
            )
            self.assertEqual(bad_order.status_code, 400)
            self.assertEqual(bad_order.json()["error_code"], "VALIDATION_ERROR")

            order_res = client.post(
                "/api/v1/orders",
                json={
                    "order_id": "ORD-2026-001",
                    "customer_id": "CUST-8899",
                    "store_id": "STORE-015",
                    "items": [{"sku": "SKU-ITEM-A", "quantity": 2, "unit_price": 150000}],
                    "total_amount": 300000,
                    "payment_status": "PAID",
                },
            )
            self.assertEqual(order_res.status_code, 202)
            self.assertEqual(order_res.json()["status"], "ACCEPTED")
            pub_mock.assert_called_once()

            stats_res = client.get("/api/v1/orders/stats")
            self.assertEqual(stats_res.status_code, 200)
            self.assertEqual(stats_res.json()["total"], 1)

    def test_integration_service_broker_failure_releases_stock_and_marks_failed(self) -> None:
        int_main = load_service_module("integration-service")
        seen_paths: list[str] = []

        def _wms_handler(req: httpx.Request) -> httpx.Response:
            seen_paths.append(req.url.path)
            if req.url.path.endswith("/reserve"):
                return httpx.Response(200, json={"reserved": True, "order_id": "ORD-FAIL-1"})
            return httpx.Response(200, json={"released": 1, "order_id": "ORD-FAIL-1"})

        with (
            patch.object(int_main, "find_order_by_idempotency", return_value=None),
            patch.object(
                int_main,
                "save_order",
                return_value={
                    "order_id": "ORD-FAIL-1",
                    "status": "ACCEPTED",
                    "correlation_id": "trace-2",
                    "created_at": "2026-12-07T08:30:00Z",
                },
            ),
            patch.object(int_main, "publish_order_created", side_effect=RuntimeError("broker down")),
            patch.object(int_main, "update_order_status") as status_mock,
            TestClient(int_main.app) as client,
        ):
            int_main.app.state.http_client.close()
            int_main.app.state.http_client = httpx.Client(transport=httpx.MockTransport(_wms_handler), timeout=1.5)
            res = client.post(
                "/api/v1/orders",
                json={
                    "order_id": "ORD-FAIL-1",
                    "customer_id": "CUST-8899",
                    "store_id": "STORE-015",
                    "items": [{"sku": "SKU-ITEM-A", "quantity": 1, "unit_price": 150000}],
                    "total_amount": 150000,
                    "payment_status": "PAID",
                },
            )
            self.assertEqual(res.status_code, 503)
            self.assertEqual(res.json()["error_code"], "BROKER_UNAVAILABLE")
            self.assertEqual(seen_paths, ["/api/v1/wms/inventory/reserve", "/api/v1/wms/inventory/release"])
            status_mock.assert_called_once_with("ORD-FAIL-1", "FAILED")

    def test_consumer_retry_three_times_then_dlq(self) -> None:
        wms_main = load_service_module("mock-wms")
        from app.consumer import DLX_NAME, QUEUE_NAME, retry_or_dlq

        published: list[tuple[str, str, dict]] = []

        class _FakeChannel:
            def basic_publish(self, exchange, routing_key, body, properties):
                published.append((exchange, routing_key, properties["headers"]))

        ch = _FakeChannel()
        props_0 = types.SimpleNamespace(headers={})
        retry_or_dlq(ch, QUEUE_NAME, props_0, b"{}", RuntimeError("db error"))
        props_3 = types.SimpleNamespace(headers={"x-retry": 3})
        retry_or_dlq(ch, QUEUE_NAME, props_3, b"{}", RuntimeError("db error"))

        self.assertEqual(published[0], ("", QUEUE_NAME, {"x-retry": 1}))
        self.assertEqual(published[1][0], DLX_NAME)
        self.assertEqual(published[1][1], QUEUE_NAME)
        self.assertEqual(published[1][2]["x-retry"], 3)
        self.assertIn("x-error", published[1][2])


if __name__ == "__main__":
    unittest.main()
