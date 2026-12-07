"""Sinh Postman Collection v2.1 từ docs/api/openapi.yaml (Gemini API + rule-fallback)."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import urllib.request

import yaml

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3-flash-preview")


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


def _rule_generate_items(spec: dict) -> list[dict]:
    items: list[dict] = []
    for path, methods in spec.get("paths", {}).items():
        if not path.startswith("/api/v1/"):
            continue
        for method, meta in methods.items():
            summary = meta.get("summary", path)
            items.append({
                "name": f"{method.upper()} {path} - {summary}",
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": ["pm.test('Phản hồi không lỗi 5xx', function () { pm.expect(pm.response.code).to.be.below(500); });"]}}],
                "request": {
                    "method": method.upper(),
                    "header": [{"key": "Authorization", "value": "Bearer {{access_token}}"}],
                    "url": {"raw": "{{base_url}}" + path, "host": ["{{base_url}}"], "path": path.strip("/").split("/")},
                },
            })
    return items


def _call_gemini_for_tests(spec: dict, api_key: str) -> list[dict] | None:
    paths_summary = {p: list(m.keys()) for p, m in spec.get("paths", {}).items()}
    prompt = (
        "Tạo JSON array các Postman v2.1 items (mỗi item có name, request, event) kiểm thử cả happy path và lỗi 400/401/404/409 "
        f"cho các API sau (chỉ trả về JSON array, không markdown): {json.dumps(paths_summary, ensure_ascii=False)}"
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={api_key}"
    req = urllib.request.Request(
        url,
        data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        text = json.loads(resp.read().decode("utf-8"))["candidates"][0]["content"]["parts"][0]["text"]
    match = re.search(r"\[.*\]", text, re.DOTALL)
    parsed = json.loads(match.group(0)) if match else None
    return parsed if isinstance(parsed, list) and parsed else None


def generate_postman_collection(openapi_path: Path, out_path: Path) -> dict:
    spec = yaml.safe_load(openapi_path.read_text(encoding="utf-8"))
    api_key = _load_env_key("GEMINI_API_KEY")
    source = "rule-fallback"
    items: list[dict] | None = None
    if api_key:
        try:
            items = _call_gemini_for_tests(spec, api_key)
            if items:
                source = "gemini"
        except Exception:
            items = None
    if not items:
        items = _rule_generate_items(spec)
    collection = {
        "info": {
            "name": f"ABC Retail AI Generated Tests ({source})",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "variable": [{"key": "base_url", "value": "http://localhost:8000"}],
        "item": items,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(collection, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"source": source, "count": len(items), "output": str(out_path)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sinh Postman Collection từ OpenAPI.")
    parser.add_argument("--openapi", type=Path, default=Path("docs/api/openapi.yaml"))
    parser.add_argument("--out", type=Path, default=Path("postman/ai-generated.postman_collection.json"))
    args = parser.parse_args(argv)
    result = generate_postman_collection(args.openapi, args.out)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
