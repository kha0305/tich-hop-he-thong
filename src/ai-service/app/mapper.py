import json
import os
import re
import time
import xml.etree.ElementTree as ET
from typing import Any

import httpx

FIELD_MAP = {
    "MA_SP": "sku",
    "MASP": "sku",
    "SKU": "sku",
    "ITEM_CODE": "sku",
    "SOLUONG": "quantity",
    "SO_LUONG": "quantity",
    "QTY": "quantity",
    "QUANTITY": "quantity",
    "GIABAN": "unitPrice",
    "GIA_BAN": "unitPrice",
    "DONGIA": "unitPrice",
    "PRICE": "unitPrice",
    "UNIT_PRICE": "unitPrice",
    "UNITPRICE": "unitPrice",
    "TEN_SP": "productName",
    "TENSP": "productName",
    "PRODUCT_NAME": "productName",
}

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3-flash-preview")


def _parse_int_vnd(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    text = re.sub(r"[.\s,đVNĐvnd]", "", str(value).strip())
    return int(text) if re.fullmatch(r"-?\d+", text) else None


def _parse_raw_payload(fmt: str, payload: Any) -> dict[str, Any]:
    if isinstance(payload, dict):
        return payload
    raw = str(payload).strip()
    if fmt == "xml" or raw.startswith("<"):
        if "<!DOCTYPE" in raw.upper() or "<!ENTITY" in raw.upper():
            raise ValueError("XML chứa DTD/ENTITY không được phép.")
        root = ET.fromstring(raw)
        return {child.tag: (child.text or "").strip() for child in root}
    parsed = json.loads(raw)
    if not isinstance(parsed, dict):
        raise ValueError("Payload JSON phải là một object.")
    return parsed


def _map_by_rules(raw_dict: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    mapped: dict[str, Any] = {}
    warnings: list[str] = []
    for key, val in raw_dict.items():
        target = FIELD_MAP.get(str(key).strip().upper())
        if not target:
            warnings.append(f"Trường '{key}' chưa có trong bảng ánh xạ và đã bỏ qua.")
            continue
        mapped[target] = _parse_int_vnd(val) if target in ("quantity", "unitPrice") else str(val).strip()
    return mapped, warnings


def _validate_canonical(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    sku = str(data.get("sku") or "").strip()
    qty = _parse_int_vnd(data.get("quantity"))
    price = _parse_int_vnd(data.get("unitPrice"))
    if not sku:
        errors.append("Thiếu hoặc rỗng trường 'sku'.")
    if qty is None or qty < 1:
        errors.append("Trường 'quantity' phải là số nguyên >= 1.")
    if price is None or price < 0:
        errors.append("Trường 'unitPrice' phải là số nguyên >= 0.")
    if errors:
        raise ValueError(" ".join(errors))
    out: dict[str, Any] = {"sku": sku, "quantity": qty, "unitPrice": price}
    if data.get("productName"):
        out["productName"] = str(data["productName"]).strip()
    return out


def _call_gemini(raw_payload: Any) -> dict[str, Any] | None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    prompt = (
        "Chuyển payload POS sau sang JSON thuần đúng schema "
        '{"sku": string, "quantity": int, "unitPrice": int, "productName"?: string}. '
        f"Chỉ trả về JSON, không markdown: {json.dumps(raw_payload, ensure_ascii=False)}"
    )
    model = os.environ.get("GEMINI_MODEL", GEMINI_MODEL)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    resp = httpx.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=10.0)
    if resp.status_code != 200:
        raise RuntimeError(f"Gemini HTTP {resp.status_code}")
    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
    match = re.search(r"\{.*\}", text, re.DOTALL)
    return json.loads(match.group(0)) if match else None


def map_pos_payload(fmt: str, payload: Any) -> dict[str, Any]:
    started = time.perf_counter()
    raw_dict = _parse_raw_payload(fmt, payload)
    warnings: list[str] = []
    source = "fallback"
    candidate: dict[str, Any] | None = None
    try:
        candidate = _call_gemini(raw_dict)
        if candidate is not None:
            source = "gemini"
    except Exception as exc:
        warnings.append(f"Gemini không khả dụng, chuyển sang fallback: {exc}")
    if candidate is None:
        candidate, rule_warnings = _map_by_rules(raw_dict)
        warnings.extend(rule_warnings)
    canonical = _validate_canonical(candidate)
    return {
        "canonical_payload": canonical,
        "mapping_source": source,
        "warnings": warnings,
        "processing_ms": max(1, int((time.perf_counter() - started) * 1000)),
    }
