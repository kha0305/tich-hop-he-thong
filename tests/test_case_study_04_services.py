import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]


def load_module(service_dir: str):
    for name in list(sys.modules):
        if name == "app" or name.startswith("app."):
            del sys.modules[name]
    service_path = str(ROOT / "src" / service_dir)
    if service_path in sys.path:
        sys.path.remove(service_path)
    sys.path.insert(0, service_path)
    import app.main as main_mod
    return main_mod


class CaseStudy04Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.env_patch = patch.dict(os.environ, {"GEMINI_API_KEY": ""})
        self.env_patch.start()

    def tearDown(self) -> None:
        self.env_patch.stop()

    def test_ai_service_json_xml_and_validation(self) -> None:
        ai_main = load_module("ai-service")
        with TestClient(ai_main.app) as client:
            self.assertEqual(client.get("/health").json()["mode"], "fallback")
            self.assertIn("MA_SP", client.get("/api/v1/ai/mapping").json()["field_map"])

            res_json = client.post(
                "/api/v1/ai/map-pos",
                json={"format": "json", "payload": {"MA_SP": "SKU123", "SOLUONG": 5, "GIABAN": "150.000", "MA_KHO": "K1"}},
            )
            self.assertEqual(res_json.status_code, 200)
            body = res_json.json()
            self.assertEqual(body["canonical_payload"], {"sku": "SKU123", "quantity": 5, "unitPrice": 150000})
            self.assertEqual(body["mapping_source"], "fallback")
            self.assertEqual(len(body["warnings"]), 1)

            res_xml = client.post(
                "/api/v1/ai/map-pos",
                json={"format": "xml", "payload": "<pos><MA_SP>SKU123</MA_SP><SOLUONG>5</SOLUONG><GIABAN>150000</GIABAN></pos>"},
            )
            self.assertEqual(res_xml.status_code, 200)
            self.assertEqual(res_xml.json()["canonical_payload"]["sku"], "SKU123")

            bad = client.post("/api/v1/ai/map-pos", json={"format": "json", "payload": {"MA_SP": "SKU123"}})
            self.assertEqual(bad.status_code, 422)
            self.assertEqual(bad.json()["error_code"], "AI_MAPPING_UNPARSEABLE")

            xxe = client.post(
                "/api/v1/ai/map-pos",
                json={"format": "xml", "payload": "<!DOCTYPE foo><pos><MA_SP>SKU123</MA_SP></pos>"},
            )
            self.assertEqual(xxe.status_code, 422)

    def test_dashboard_endpoints_and_static_ui(self) -> None:
        dash_main = load_module("dashboard-service")
        fake_snap = {"timestamp": "2026-12-07T00:00:00Z", "containers": [], "services": [], "queues": [], "dlq_count": 0, "metrics": {}}
        with (
            patch.object(dash_main, "collect_snapshot", return_value=fake_snap),
            patch.object(dash_main, "peek_dlq_messages", return_value=[{"payload": '{"order_id":"ORD-1"}'}]),
            patch.object(dash_main, "run_ai_convert", return_value={"status_code": 200, "result": {"mapping_source": "fallback"}}),
            TestClient(dash_main.app) as client,
        ):
            self.assertEqual(client.get("/health").status_code, 200)
            home = client.get("/")
            self.assertEqual(home.status_code, 200)
            self.assertIn("Trung tâm Giám sát Tích hợp CEO", home.text)
            self.assertEqual(client.get("/api/snapshot").json()["dlq_count"], 0)
            self.assertEqual(len(client.get("/api/scenarios/dlq-peek").json()["messages"]), 1)
            conv = client.post("/api/scenarios/ai-convert", json={"format": "json", "payload": {"MA_SP": "SKU123"}})
            self.assertEqual(conv.status_code, 200)

    def test_aiops_testgen_and_log_diagnosis_fallback(self) -> None:
        from scripts.aiops.aiops import diagnose_logs
        from scripts.aiops.testgen import generate_postman_collection

        with tempfile.TemporaryDirectory() as tmp:
            out_file = Path(tmp) / "ai.postman_collection.json"
            res = generate_postman_collection(ROOT / "docs" / "api" / "openapi.yaml", out_file)
            self.assertEqual(res["source"], "rule-fallback")
            self.assertGreaterEqual(res["count"], 8)
            parsed = json.loads(out_file.read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(parsed["item"]), 8)

        diag = diagnose_logs("2026-12-07 ERROR Simulated TMS downstream failure for DLQ test")
        self.assertEqual(diag["source"], "rule-fallback")
        self.assertEqual(diag["findings"][0]["pattern"], "Simulated TMS downstream failure")


if __name__ == "__main__":
    unittest.main()
