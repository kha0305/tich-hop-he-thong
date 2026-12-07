<!-- Nguồn trong zip: scripts/aiops/aiops.py -->

```python
#!/usr/bin/env python3
"""Tro ly van hanh don gian (Case Study 4.2 - Ung dung 2).

Doc 20 dong log gan nhat cua mot container Docker (mac dinh cs02-tms),
gui cho LLM (Ollama) de phan tich nguyen nhan loi va goi y cach khac phuc.
Neu khong goi duoc LLM thi chan doan theo quy tac tu khoa (ghi ro trong ket qua).

Chay:  python scripts/aiops/aiops.py
       python scripts/aiops/aiops.py --container cs02-gateway
       python scripts/aiops/aiops.py --file error.log
Yêu cầu: Docker đang chạy (nếu đọc log container) và Ollama đang chạy
         trên máy (mặc định http://localhost:11434, model llama3.2).
         Chỉ dùng thư viện chuẩn của Python, không cần cài thêm gì.
"""

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

# (từ khóa bắt buộc phải có TẤT CẢ, từ khóa chỉ cần có 1 TRONG SỐ ĐÓ,
#  (nguyên nhân, cách khắc phục)) - dùng khi LLM không trả lời.
# Thứ tự quan trọng: kiểm tra 502 trước, vì log gateway thường có cả chữ
# "Connection refused" nhưng nguyên nhân thật là gateway không gọi được service.
QUY_TAC = [
    (
        ["502"], [],
        (
            "Gateway khong goi duoc service phia sau (service doi dia chi IP sau khi build lai, hoac service chua len).",
            "1. Kiem tra container dich con chay khong: docker ps\n"
            "2. Neu moi build lai service thi chay: docker restart cs02-gateway\n"
            "3. Neu service chua len thi chay lai: docker compose up -d trong thu muc infra.",
        ),
    ),
    (
        # ECONNREFUSED mot minh chua du: chi khi kem theo dau hieu cua RabbitMQ
        # (cong 5672, chu broker/amqp/rabbitmq) moi ket luan la mat ket noi broker.
        ["ECONNREFUSED"], ["5672", "broker", "amqp", "rabbitmq"],
        (
            "RabbitMQ bi mat ket noi (service khong noi duoc toi broker).",
            "1. Kiem tra container rabbitmq con chay khong: docker ps | findstr rabbitmq\n"
            "2. Neu da dung thi khoi dong lai: docker start cs02-rabbitmq\n"
            "3. Kiem tra lai log sau vai giay.",
        ),
    ),
    (
        ["INSUFFICIENT_STOCK"], [],
        (
            "Het hang (ton kho SKU-001 da ve 0 do chay test hoac tao don nhieu lan).",
            "Chay lai file reset-db.ps1 o thu muc goc de nap lai kho (SKU-001 = 20), roi tao don lai.",
        ),
    ),
    (
        ["TOKEN_EXPIRED"], [],
        (
            "Token JWT het han (token chi co hieu luc 1 gio).",
            "Dang nhap lai de lay token moi (POST /api/auth/login) roi goi lai request.",
        ),
    ),
    (
        ["INVALID_TOKEN"], [],
        (
            "Token JWT sai hoac het han.",
            "Dang nhap lai de lay token moi (POST /api/auth/login) roi goi lai request.",
        ),
    ),
    (
        ["SKU_NOT_FOUND"], [],
        (
            "SKU khong ton tai trong kho.",
            "Chay lai file reset-db.ps1 o thu muc goc de nap lai du lieu mau, roi thu lai.",
        ),
    ),
    (
        ["ORDER_NOT_FOUND"], [],
        (
            "Don hang khong ton tai.",
            "Kiem tra lai ma don; neu database moi xoa (docker compose down -v) thi chay lai reset-db.ps1.",
        ),
    ),
    (
        ["CUSTOMER_NOT_FOUND"], [],
        (
            "Khach hang khong ton tai.",
            "Chay lai file reset-db.ps1 o thu muc goc de nap lai du lieu mau, roi thu lai.",
        ),
    ),
    (
        ["timeout"], [],
        (
            "Service phan hoi qua cham hoac bi ngat (thuong gap khi LLM chay tren CPU hoac container vua khoi dong).",
            "1. Doi them it phut roi thu lai (lan goi LLM dau co the mat 1-2 phut).\n"
            "2. Neu container vua khoi dong thi doi no len han roi thu lai.",
        ),
    ),
    (
        ["ETIMEDOUT"], [],
        (
            "Service phan hoi qua cham (het thoi gian cho).",
            "Kiem tra container dich con chay khong: docker ps; neu vua khoi dong thi doi them roi thu lai.",
        ),
    ),
    (
        ["aborted"], [],
        (
            "Request bi ngat giua chung (thuong la het thoi gian cho).",
            "Doi them roi thu lai; neu la goi LLM thi lan dau co the mat 1-2 phut.",
        ),
    ),
    (
        ["duplicate key"], [],
        (
            "Loi du lieu trung lap (khoa chinh da ton tai).",
            "Kiem tra lai eventId/orderId co bi dung lai khong; neu demo DLQ thi doi sang eventId/orderId moi.",
        ),
    ),
    (
        ["FK violation"], [],
        (
            "Loi khoa ngoai (du lieu tham chieu khong ton tai).",
            "Kiem tra lai orderId/customerId trong su kien co ton tai trong database khong.",
        ),
    ),
]

def doc_log_container(container, so_dong):
    """Doc log container qua docker logs. Tra ve list dong log, hoac None neu loi."""
    try:
        chay = subprocess.run(
            ["docker", "logs", "--tail", str(so_dong), container],
            capture_output=True, timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as err:
        print("Khong chay duoc lenh docker logs: %s" % err)
        return None
    if chay.returncode != 0:
        loi = (chay.stderr or b"").decode("utf-8", errors="replace")
        print("Docker bao loi: %s" % (loi or "khong ro").strip())
        return None
    # Log co chu tieng Viet (UTF-8). Giai ma thu cong theo UTF-8, ky tu loi
    # thi thay the chu khong vo — khong dung text=True vi tren Windows no
    # dung bang ma cp1252 va lam vo byte tieng Viet (loi UnicodeDecodeError).
    noi_dung = (chay.stdout or b"").decode("utf-8", errors="replace")
    noi_dung += (chay.stderr or b"").decode("utf-8", errors="replace")
    return [d for d in noi_dung.splitlines() if d.strip()]

def doc_log_file(duong_dan, so_dong):
    """Doc N dong cuoi cua mot file log."""
    try:
        with open(duong_dan, "r", encoding="utf-8", errors="replace") as f:
            dong = f.read().splitlines()
    except OSError as err:
        print("Khong doc duoc file %s: %s" % (duong_dan, err))
        return None
    return [d for d in dong if d.strip()][-so_dong:]

def goi_llm(ollama_url, model, prompt, timeout):
    """Gọi Ollama /api/chat, trả về nội dung text của LLM (hoặc None nếu lỗi)."""
    payload = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0.2},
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

def chan_doan_quy_tac(dong_log):
    """Chẩn đoán theo từ khóa trong log (dùng khi LLM không trả lời)."""
    gop = "\n".join(dong_log).lower()
    for bat_buoc, chi_can_mot, (nguyen_nhan, cach_sua) in QUY_TAC:
        if all(t.lower() in gop for t in bat_buoc) and (
            not chi_can_mot or any(t.lower() in gop for t in chi_can_mot)
        ):
            return nguyen_nhan, cach_sua
    return (
        "Chua xac dinh duoc nguyen nhan tu cac dong log nay.",
        "Xem them log (tang --lines) hoac kiem tra trang thai container: docker ps, docker logs <ten-container>.",
    )

def main():
    parser = argparse.ArgumentParser(
        description="Doc log container roi nho LLM phan tich nguyen nhan loi."
    )
    parser.add_argument(
        "--container", default="cs02-tms",
        help="Ten container can doc log (mac dinh cs02-tms)",
    )
    parser.add_argument(
        "--file", default=None,
        help="Doc log tu file thay vi container (vi du: error.log)",
    )
    parser.add_argument(
        "--lines", type=int, default=20,
        help="So dong log gan nhat lay de phan tich (mac dinh 20)",
    )
    parser.add_argument(
        "--ollama", default=os.environ.get("OLLAMA_URL", "http://localhost:11434"),
        help="Dia chi Ollama (mac dinh http://localhost:11434)",
    )
    parser.add_argument(
        "--model", default=os.environ.get("OLLAMA_MODEL", "llama3.2"),
        help="Ten model Ollama (mac dinh llama3.2)",
    )
    parser.add_argument(
        "--timeout", type=int, default=180,
        help="So giay cho LLM tra loi toi da (mac dinh 180)",
    )
    args = parser.parse_args()

    if args.file:
        dong_log = doc_log_file(args.file, args.lines)
        nguon = "file %s" % args.file
    else:
        dong_log = doc_log_container(args.container, args.lines)
        nguon = "container %s" % args.container

    if dong_log is None:
        return 2
    if not dong_log:
        print("Khong co dong log nao trong %s." % nguon)
        return 2

    print("=== %d dong log gan nhat (%s) ===" % (len(dong_log), nguon))
    for dong in dong_log:
        print(dong)
    print("=" * 60)

    prompt = (
        "Ban la tro ly van hanh he thong tich hop (Node.js, Docker, RabbitMQ, Nginx).\n"
        "Day la %d dong log gan nhat cua %s:\n\n%s\n\n"
        "Hay phan tich bang tieng Viet, ngan gon, dung dang:\n"
        "Nguyen nhan co the: (1-2 cau)\n"
        "Cach khac phuc: (cac buoc danh so, cu the bang lenh neu co)\n"
        "Muc do: (nghiem trong / trung binh / nhe)"
        % (len(dong_log), nguon, "\n".join(dong_log))
    )
    print("Dang nho LLM (%s) phan tich, xin doi..." % args.model)
    tra_loi = goi_llm(args.ollama, args.model, prompt, args.timeout)

    print("=== Ket qua phan tich ===")
    if tra_loi:
        print("Nguon: LLM (%s)" % args.model)
        print(tra_loi.strip())
    else:
        nguyen_nhan, cach_sua = chan_doan_quy_tac(dong_log)
        print("Nguon: chan doan theo quy tac (LLM khong tra loi duoc)")
        print("Nguyen nhan co the: %s" % nguyen_nhan)
        print("Cach khac phuc:\n%s" % cach_sua)
    return 0

if __name__ == "__main__":
    sys.exit(main())
```
