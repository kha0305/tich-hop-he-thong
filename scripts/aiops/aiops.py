"""Trợ lý AIOps: đọc log container hoặc file log và chẩn đoán sự cố (Gemini API + rule-fallback)."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import urllib.request

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3-flash-preview")

DIAGNOSIS_RULES = [
    ("Simulated TMS downstream failure", "Kịch bản giả lập lỗi TMS đang bật; consumer đã retry và đẩy sang DLQ.", "Kiểm tra q.dlq.orders trên RabbitMQ/Dashboard và gửi lại đơn mới khi tắt cờ lỗi."),
    ("BROKER_UNAVAILABLE", "Không kết nối được tới RabbitMQ khi publish sự kiện.", "Kiểm tra container abc-rabbitmq bằng 'docker compose ps' và đảm bảo cổng 5672 sẵn sàng."),
    ("INSUFFICIENT_STOCK", "Tồn kho SKU trong wms_db không đủ cho số lượng đặt hàng.", "Kiểm tra tồn kho WMS hoặc chạy scripts/reset-db.ps1 để khôi phục dữ liệu mẫu."),
    ("429", "Kong Gateway đã kích hoạt Rate Limiting do vượt quá ngưỡng request/giây hoặc /phút.", "Giảm tần suất gọi hoặc chờ hết cửa sổ thời gian Rate Limit của Kong."),
    ("401", "Thiếu, hết hạn hoặc sai chữ ký JWT khi đi qua Kong Gateway.", "Gọi lại POST /api/v1/auth/token để lấy access_token mới."),
    ("DLQ", "Consumer gặp lỗi quá số lần thử lại và đã chuyển tin nhắn sang Dead Letter Queue.", "Mở CEO Dashboard -> Xem DLQ hoặc RabbitMQ Management để kiểm tra payload lỗi."),
]


def _load_env_key(key: str) -> str:
    if key in os.environ:
        return os.environ[key].strip()
    env_file = Path(".env")
    if not env_file.exists():
        return ""
    for line in env_file.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"{key}="):
            return line.split("=", 1)[1].strip()
    return ""


def read_logs(container: str, lines: int, log_file: Path | None) -> str:
    if log_file is not None:
        all_lines = log_file.read_text(encoding="utf-8", errors="replace").splitlines()
        return "\n".join(all_lines[-lines:])
    proc = subprocess.run(
        ["docker", "logs", "--tail", str(lines), container],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=5,
    )
    return (proc.stdout + "\n" + proc.stderr).strip()


def _rule_diagnose(log_text: str) -> dict:
    findings = [
        {"pattern": pattern, "cause": cause, "action": action}
        for pattern, cause, action in DIAGNOSIS_RULES
        if pattern.lower() in log_text.lower()
    ]
    if not findings:
        findings.append({"pattern": "NONE", "cause": "Không phát hiện mẫu lỗi nghiêm trọng trong đoạn log.", "action": "Tiếp tục theo dõi qua CEO Dashboard hoặc tăng số dòng --lines."})
    return {"source": "rule-fallback", "findings": findings}


def _call_gemini_diagnose(log_text: str, api_key: str) -> dict | None:
    prompt = f"Phân tích ngắn gọn bằng tiếng Việt nguyên nhân gốc và cách khắc phục từ đoạn log sau:\n{log_text[-4000:]}"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={api_key}"
    req = urllib.request.Request(
        url,
        data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        text = json.loads(resp.read().decode("utf-8"))["candidates"][0]["content"]["parts"][0]["text"]
    return {"source": "gemini", "summary": text.strip()}


def diagnose_logs(log_text: str) -> dict:
    api_key = _load_env_key("GEMINI_API_KEY")
    if api_key:
        try:
            res = _call_gemini_diagnose(log_text, api_key)
            if res:
                return res
        except Exception:
            pass
    return _rule_diagnose(log_text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Chẩn đoán log container bằng AIOps.")
    parser.add_argument("--container", default="abc-mock-tms")
    parser.add_argument("--lines", type=int, default=30)
    parser.add_argument("--file", type=Path, default=None)
    args = parser.parse_args(argv)
    log_text = read_logs(args.container, args.lines, args.file)
    print(json.dumps(diagnose_logs(log_text), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
