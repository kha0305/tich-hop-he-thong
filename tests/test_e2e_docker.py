import concurrent.futures
import os
from pathlib import Path
import time
import unittest

import httpx

ROOT = Path(__file__).resolve().parents[1]


def _load_env() -> dict[str, str]:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return {}
    return dict(
        line.split("=", 1)
        for line in env_path.read_text(encoding="utf-8").splitlines()
        if "=" in line and not line.startswith("#")
    )


@unittest.skipUnless(os.environ.get("RUN_E2E") == "1", "Bỏ qua E2E Docker khi không đặt RUN_E2E=1")
class DockerEndToEndTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.env = _load_env()
        cls.gateway = "http://localhost:8000"
        cls.dashboard = "http://localhost:3000"
        for _ in range(20):
            try:
                if httpx.get(f"{cls.gateway}/health", timeout=2.0).status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(1)
        tok = httpx.post(
            f"{cls.gateway}/api/v1/auth/token",
            json={"client_id": cls.env["AUTH_CLIENT_ID"], "client_secret": cls.env["AUTH_CLIENT_SECRET"]},
            timeout=3.0,
        )
        tok.raise_for_status()
        cls.headers = {"Authorization": f"Bearer {tok.json()['access_token']}"}

    def test_scenario_1_order_flow_and_concurrency(self) -> None:
        r_order = httpx.post(
            f"{self.gateway}/api/v1/orders",
            headers=self.headers,
            json={
                "order_id": "ORD-E2E-CS04-01",
                "customer_id": "CUST-8899",
                "store_id": "STORE-015",
                "items": [{"sku": "SKU-ITEM-A", "quantity": 2, "unit_price": 150000}],
                "total_amount": 300000,
                "payment_status": "PAID",
            },
            timeout=3.0,
        )
        self.assertEqual(r_order.status_code, 202)
        status = None
        for _ in range(15):
            time.sleep(0.4)
            detail = httpx.get(f"{self.gateway}/api/v1/orders/ORD-E2E-CS04-01", headers=self.headers, timeout=2.0)
            status = detail.json().get("status")
            if status == "CONFIRMED":
                break
        self.assertEqual(status, "CONFIRMED")

        def _hit(idx: int) -> int:
            return httpx.post(
                f"{self.gateway}/api/v1/orders",
                headers=self.headers,
                json={
                    "order_id": f"ORD-CONC-{idx:02d}",
                    "customer_id": "CUST-8899",
                    "store_id": "STORE-015",
                    "items": [{"sku": "SKU123", "quantity": 5, "unit_price": 650000}],
                    "total_amount": 3250000,
                    "payment_status": "PAID",
                },
                timeout=5.0,
            ).status_code

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
            codes = list(pool.map(_hit, range(10)))
        self.assertEqual(codes.count(202), 6)
        self.assertEqual(codes.count(409), 4)

    def test_scenario_2_stock_and_rate_limiting_429(self) -> None:
        t0 = time.perf_counter()
        ok = httpx.get(f"{self.gateway}/api/v1/products/SKU-ITEM-A/stock", headers=self.headers, timeout=2.0)
        self.assertEqual(ok.status_code, 200)
        self.assertLess((time.perf_counter() - t0) * 1000, 200)

        spam = httpx.post(f"{self.dashboard}/api/scenarios/spam-stock", json={"count": 50}, timeout=15.0)
        self.assertEqual(spam.status_code, 200)
        self.assertGreater(spam.json()["rate_limited_429"], 0)

    def test_scenario_3_retry_three_times_to_dlq_and_peek(self) -> None:
        res = httpx.post(f"{self.dashboard}/api/scenarios/trigger-dlq", timeout=10.0)
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json()["ok"])
        time.sleep(1.0)
        peek = httpx.get(f"{self.dashboard}/api/scenarios/dlq-peek?queue=q.dlq.orders&count=5", timeout=3.0)
        self.assertEqual(peek.status_code, 200)
        self.assertGreaterEqual(len(peek.json()["messages"]), 1)

    def test_scenario_4_ai_data_mapping_via_gateway_and_dashboard(self) -> None:
        gw_res = httpx.post(
            f"{self.gateway}/api/v1/ai/map-pos",
            headers=self.headers,
            json={"format": "json", "payload": {"MA_SP": "SKU123", "SOLUONG": 5, "GIABAN": "150.000"}},
            timeout=15.0,
        )
        self.assertEqual(gw_res.status_code, 200)
        self.assertEqual(gw_res.json()["canonical_payload"], {"sku": "SKU123", "quantity": 5, "unitPrice": 150000})

        dash_xml = httpx.post(
            f"{self.dashboard}/api/scenarios/ai-convert",
            json={"format": "xml", "payload": "<pos><MA_SP>SKU123</MA_SP><SOLUONG>5</SOLUONG><GIABAN>150000</GIABAN></pos>"},
            timeout=15.0,
        )
        self.assertEqual(dash_xml.status_code, 200)
        self.assertEqual(dash_xml.json()["canonical_payload"]["unitPrice"], 150000)

    def test_scenario_5_dashboard_snapshot_and_containers(self) -> None:
        snap = httpx.get(f"{self.dashboard}/api/snapshot", timeout=5.0)
        self.assertEqual(snap.status_code, 200)
        body = snap.json()
        self.assertEqual(len(body["services"]), 6)
        self.assertTrue(all(s["online"] for s in body["services"]))
        self.assertGreaterEqual(len(body["containers"]), 9)
        self.assertGreaterEqual(body["dlq_count"], 1)


if __name__ == "__main__":
    unittest.main()
