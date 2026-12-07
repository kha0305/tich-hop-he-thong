<!-- Nguồn trong zip: scripts/aiops/testgen.py -->

```python
#!/usr/bin/env python3
"""Sinh Postman Collection tu file OpenAPI bang LLM (Case Study 4.2 - Ung dung 1).

Chay:  python scripts/aiops/testgen.py
Yêu cầu: Ollama đang chạy trên máy (mặc định http://localhost:11434)
         và đã pull model llama3.2 (ollama pull llama3.2).
         Chỉ dùng thư viện chuẩn của Python, không cần cài thêm gì.

Cách hoạt động:
  1. Đọc docs/api/openapi.json (mô tả đúng API thật qua gateway).
  2. Chia các endpoint thành từng nhóm nhỏ (6 endpoint/nhóm) rồi nhờ LLM
     sinh request cho từng nhóm. Chia nhỏ vì model chay local (llama3.2)
     có cửa sổ nhớ hẹp: gửi cả spec 17KB một lần thì model không thấy hết
     nên hay trả về JSON sai.
  3. Kiểm tra từng nhóm trả về có đúng dạng Postman không; sai thì nhờ LLM
     sửa 1 lần (lần sửa nào cũng gửi lại spec của nhóm đó, vì mỗi lần gọi
     LLM là độc lập, model không nhớ lần trước).
  4. Nhóm nào LLM vẫn không sinh được thì sinh theo quy tắc từ spec
     (ghi rõ trong file kết quả nhóm nào là bản theo quy tắc).
  5. Gộp tất cả thành một collection, ghi ra
     tests/postman/IS-CaseStudy02-AI-Generated.postman_collection.json.
     Câu trả lời thô của LLM được lưu kèm ở file .debug.txt cùng thư mục
     để đối chiếu khi cần.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_SPEC = os.path.join(PROJECT_ROOT, "docs", "api", "openapi.json")
DEFAULT_OUT = os.path.join(
    PROJECT_ROOT, "tests", "postman", "IS-CaseStudy02-AI-Generated.postman_collection.json"
)
SO_ENDPOINT_MOI_NHOM = 6

def goi_llm(ollama_url, model, prompt, timeout):
    """Gọi Ollama /api/chat, trả về nội dung text của LLM (hoặc None nếu lỗi)."""
    payload = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0.2, "num_ctx": 8192, "num_predict": 4096},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        ollama_url.rstrip("/") + "/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data.get("message", {}).get("content", "")
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as err:
        print("Khong goi duoc LLM: %s" % err)
        return None

def trich_mang_json(text):
    """Lấy mảng JSON trong câu trả lời của LLM (bỏ phần markdown bao quanh nếu có)."""
    if not text:
        return None
    text = text.strip()
    if "```" in text:
        start = text.find("```json")
        if start >= 0:
            start = text.find("\n", start) + 1
        else:
            start = text.find("```") + 3
            start = text.find("\n", start) + 1
        end = text.find("```", start)
        text = text[start:end] if end > start else text[start:]
    try:
        data = json.loads(text)
        if isinstance(data, dict) and isinstance(data.get("item"), list):
            return data["item"]
        if isinstance(data, list):
            return data
    except json.JSONDecodeError:
        pass
    start = text.find("[")
    end = text.rfind("]")
    if start < 0 or end <= start:
        return None
    try:
        data = json.loads(text[start : end + 1])
        return data if isinstance(data, list) else None
    except json.JSONDecodeError:
        return None

def kiem_tra_items(items):
    """Kiểm tra danh sách item Postman có dùng được không."""
    if not isinstance(items, list) or not items:
        return "Khong co item nao"
    for item in items:
        req = item.get("request") if isinstance(item, dict) else None
        if not isinstance(req, dict) or "method" not in req or "url" not in req:
            return "Co item thieu method hoac url"
    return None

def vi_du_theo_schema(schema, spec):
    """Tạo giá trị ví dụ từ một schema (dùng cho bản theo quy tắc)."""
    if not isinstance(schema, dict):
        return "test"
    if "$ref" in schema:
        ref = schema["$ref"].split("/")[-1]
        return vi_du_theo_schema(spec["components"]["schemas"].get(ref, {}), spec)
    if "example" in schema:
        return schema["example"]
    t = schema.get("type", "string")
    if t == "integer":
        return 1
    if t == "number":
        return 1
    if t == "boolean":
        return True
    if t == "array":
        return [vi_du_theo_schema(schema.get("items", {}), spec)]
    if t == "object":
        return {
            k: vi_du_theo_schema(v, spec)
            for k, v in schema.get("properties", {}).items()
        }
    return "test"

def mo_ta_ngan_gon(method, path, op, spec):
    """Mô tả 1 endpoint bằng 1 dòng ngắn để đưa vào prompt (tiết kiệm token)."""
    dong = "%s %s" % (method.upper(), path)
    if "security" in op:
        dong += " [can token]"
    req_body = op.get("requestBody", {})
    content = req_body.get("content", {}).get("application/json", {})
    if content.get("schema"):
        dong += " body: %s" % json.dumps(
            vi_du_theo_schema(content["schema"], spec), ensure_ascii=False
        )
    for param in op.get("parameters", []):
        if param.get("in") == "path":
            ex = vi_du_theo_schema(param.get("schema", {}), spec)
            dong = dong.replace("{" + param["name"] + "}", str(ex))
    codes = sorted(
        int(c) for c in op.get("responses", {}).keys() if str(c).isdigit()
    )
    dong += " -> %s" % ", ".join(str(c) for c in codes)
    return dong

def tao_prompt_nhom(cac_mo_ta):
    return (
        "You are a test engineer. Generate Postman request items for the API "
        "operations below. Return ONLY a JSON array of Postman v2.1 items, "
        "no markdown, no explanation.\n\n"
        "Rules:\n"
        "- Each item: {\"name\": \"...\", \"request\": {\"method\": \"...\", "
        "\"header\": [...], \"url\": \"...\", \"body\": {...}}, "
        "\"event\": [{\"listen\": \"test\", \"script\": {\"exec\": "
        "[\"pm.test(...)\"], \"type\": \"text/javascript\"}}]}.\n"
        "- URL string form with {{baseUrl}} prefix, e.g. "
        "\"url\": \"{{baseUrl}}/api/orders/\". Protected operations use header "
        "Authorization: Bearer {{token}}.\n"
        "- Request names in Vietnamese, short.\n"
        "- For each operation: one happy-path request with the example values, "
        "plus negative cases where the operation lists that code: protected "
        "operation without token -> 401, invalid body -> 400, unknown id -> 404, "
        "out of stock -> 409.\n"
        "- Each request's test script checks the expected status code.\n\n"
        "Operations:\n" + "\n".join(cac_mo_ta)
    )

def tao_request_quy_tac(method, path, op, spec):
    """Tạo 1 request Postman từ 1 operation trong spec (bản theo quy tắc)."""
    url = "{{baseUrl}}" + path
    headers = [{"key": "Content-Type", "value": "application/json"}]
    body = None
    if "security" in op:
        headers.append({"key": "Authorization", "value": "Bearer {{token}}"})
    for param in op.get("parameters", []):
        if param.get("in") == "path":
            ex = vi_du_theo_schema(param.get("schema", {}), spec)
            url = url.replace("{" + param["name"] + "}", str(ex))
    req_body = op.get("requestBody", {})
    content = req_body.get("content", {}).get("application/json", {})
    if content.get("schema"):
        body = {
            "mode": "raw",
            "raw": json.dumps(vi_du_theo_schema(content["schema"], spec), ensure_ascii=False),
        }
    codes = [int(c) for c in op.get("responses", {}).keys() if str(c).isdigit()]
    ok_code = 200 if 200 in codes else (201 if 201 in codes else (202 if 202 in codes else codes[0]))
    request = {"method": method.upper(), "header": headers, "url": url}
    if body:
        request["body"] = body
    test = [
        "pm.test(\"Status la %d\", function () { pm.response.to.have.status(%d); });"
        % (ok_code, ok_code)
    ]
    return {
        "name": "%s %s" % (method.upper(), path),
        "request": request,
        "event": [{"listen": "test", "script": {"exec": test, "type": "text/javascript"}}],
    }

def tao_items_quy_tac(nhom, spec):
    """Sinh items theo quy tắc cho 1 nhóm endpoint (không dùng LLM)."""
    items = []
    for method, path, op in nhom:
        items.append(tao_request_quy_tac(method, path, op, spec))
        if "security" in op:
            no_token = tao_request_quy_tac(method, path, op, spec)
            no_token["name"] = "%s %s (khong token -> 401)" % (method.upper(), path)
            no_token["request"]["header"] = [
                h for h in no_token["request"]["header"] if h["key"] != "Authorization"
            ]
            no_token["event"] = [
                {
                    "listen": "test",
                    "script": {
                        "exec": [
                            "pm.test(\"Status la 401\", function () { pm.response.to.have.status(401); });"
                        ],
                        "type": "text/javascript",
                    },
                }
            ]
            items.append(no_token)
    return items

def dem_request(collection):
    """Đếm số request trong collection (kể cả request nằm trong folder)."""
    count = 0

    def duyet(items):
        nonlocal count
        for item in items or []:
            if "request" in item:
                count += 1
            if "item" in item:
                duyet(item["item"])

    duyet(collection.get("item", []))
    return count

def main():
    parser = argparse.ArgumentParser(
        description="Sinh Postman Collection tu OpenAPI bang LLM (Ollama)."
    )
    parser.add_argument("--spec", default=DEFAULT_SPEC, help="Duong dan file OpenAPI JSON")
    parser.add_argument("--out", default=DEFAULT_OUT, help="Duong dan file collection ghi ra")
    parser.add_argument(
        "--ollama", default=os.environ.get("OLLAMA_URL", "http://localhost:11434"),
        help="Dia chi Ollama (mac dinh http://localhost:11434)",
    )
    parser.add_argument(
        "--model", default=os.environ.get("OLLAMA_MODEL", "llama3.2"),
        help="Ten model Ollama (mac dinh llama3.2)",
    )
    parser.add_argument(
        "--timeout", type=int, default=300,
        help="So giay cho LLM tra loi toi da cho moi nhom (mac dinh 300)",
    )
    args = parser.parse_args()

    try:
        with open(args.spec, "r", encoding="utf-8") as f:
            spec = json.load(f)
    except (OSError, json.JSONDecodeError) as err:
        print("Khong doc duoc file spec %s: %s" % (args.spec, err))
        return 2

    ops = []
    for path, methods in spec.get("paths", {}).items():
        for method, op in methods.items():
            if method in ("get", "post", "put", "patch", "delete"):
                ops.append((method, path, op))
    if not ops:
        print("File spec khong co endpoint nao.")
        return 2

    nhoms = [ops[i : i + SO_ENDPOINT_MOI_NHOM] for i in range(0, len(ops), SO_ENDPOINT_MOI_NHOM)]
    print("Dang nho LLM (%s) sinh collection: %d endpoint, chia %d nhom ..." % (args.model, len(ops), len(nhoms)))
    print("Moi nhom co the mat 1-2 phut vi chay tren may thuong, xin doi.")

    tat_ca_items = [
        {
            "name": "00 - Login lay token (JWT)",
            "request": {
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "url": "{{baseUrl}}/api/auth/login",
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({"username": "admin", "password": "admin123"}),
                },
            },
            "event": [
                {
                    "listen": "test",
                    "script": {
                        "exec": [
                            "var json = pm.response.json();",
                            "if (json.token) { pm.collectionVariables.set(\"token\", json.token); }",
                            "pm.test(\"Login tra token\", function () { pm.expect(json.token).to.exist; });",
                        ],
                        "type": "text/javascript",
                    },
                }
            ],
        }
    ]
    nhom_quy_tac = []
    debug_lines = []

    for so_nhom, nhom in enumerate(nhoms, 1):
        mo_ta = [mo_ta_ngan_gon(m, p, o, spec) for m, p, o in nhom]
        print("Nhom %d/%d (%d endpoint)..." % (so_nhom, len(nhoms), len(nhom)))
        tra_loi = goi_llm(args.ollama, args.model, tao_prompt_nhom(mo_ta), args.timeout)
        debug_lines.append("=== Nhom %d (lan 1) ===\n%s\n" % (so_nhom, tra_loi or "(LLM khong tra loi)"))
        items = trich_mang_json(tra_loi) if tra_loi else None
        loi = (
            kiem_tra_items(items)
            if items
            else ("JSON tra ve khong hop le" if tra_loi else "LLM khong tra loi")
        )
        if loi:
            print("  Nhom %d chua dung (%s), nho LLM sua 1 lan..." % (so_nhom, loi))
            sua_prompt = (
                tao_prompt_nhom(mo_ta)
                + "\n\nYour previous answer was invalid because: %s. "
                "Return ONLY the corrected JSON array, no markdown, no explanation." % loi
            )
            tra_loi2 = goi_llm(args.ollama, args.model, sua_prompt, args.timeout)
            debug_lines.append("=== Nhom %d (lan sua) ===\n%s\n" % (so_nhom, tra_loi2 or "(LLM khong tra loi)"))
            items2 = trich_mang_json(tra_loi2) if tra_loi2 else None
            loi2 = (
                kiem_tra_items(items2)
                if items2
                else ("JSON tra ve khong hop le" if tra_loi2 else "LLM khong tra loi")
            )
            if not loi2:
                items = items2
                print("  Nhom %d: LLM da sua xong." % so_nhom)
            else:
                print("  Nhom %d van khong sinh duoc (%s), dung ban theo quy tac cho nhom nay." % (so_nhom, loi2))
                items = tao_items_quy_tac(nhom, spec)
                nhom_quy_tac.append(so_nhom)
        tat_ca_items.extend(items)

    if nhom_quy_tac:
        if len(nhom_quy_tac) == len(nhoms):
            engine = "rule-fallback"
            mo_ta_engine = (
                "Tat ca cac nhom deu sinh theo quy tac vi LLM khong tra loi duoc. "
                "Chay lai script khi Ollama san sang de lay ban do LLM sinh."
            )
        else:
            engine = "hon hop (LLM + theo quy tac)"
            mo_ta_engine = (
                "Nhom %s sinh theo quy tac vi LLM khong tra loi duoc; cac nhom con lai do LLM sinh. "
                "Chay lai script khi Ollama san sang de lay ban day du do LLM sinh."
                % ", ".join(str(n) for n in nhom_quy_tac)
            )
    else:
        engine = "llm"
        mo_ta_engine = "Sinh bang LLM (%s) theo tung nhom endpoint tu docs/api/openapi.json." % args.model

    collection = {
        "info": {
            "name": "IS-CaseStudy02 AI Generated",
            "description": mo_ta_engine,
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "variable": [
            {"key": "baseUrl", "value": "http://localhost:8080"},
            {"key": "token", "value": ""},
        ],
        "item": tat_ca_items,
    }

    try:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(collection, f, ensure_ascii=False, indent=2)
        debug_path = os.path.splitext(args.out)[0] + ".debug.txt"
        with open(debug_path, "w", encoding="utf-8") as f:
            f.write("\n".join(debug_lines))
    except OSError as err:
        print("Khong ghi duoc file: %s" % err)
        return 1

    print("Xong: %s" % args.out)
    print("So request: %d | Cach sinh: %s" % (dem_request(collection), engine))
    if nhom_quy_tac:
        print("Luu y: %s" % mo_ta_engine)
    else:
        print("Mo Postman -> Import file nay, chay request \"00 - Login lay token (JWT)\" truoc roi moi chay cac request khac.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
```
