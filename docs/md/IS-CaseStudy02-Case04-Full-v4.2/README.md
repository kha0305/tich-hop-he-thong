<!-- Nguồn trong zip: README.md -->

# Case Study 02 — Omnichannel Retail Integration

Triển khai theo **Hướng dẫn triển khai chi tiết Case Study 02** (SE445):
Presentation Integration + Functional Integration, Order Flow 6 bước,
PostgreSQL + RabbitMQ + Nginx Gateway + Node.js/Express.

Sơ đồ kiến trúc: `docs/architecture/07-hinh-1-trong-file-pdf-moi.png`
(Hình 1 trích nguyên từ file hướng dẫn, thay thế các sơ đồ cũ).

## 1. Prerequisites

- Windows 10/11 64-bit, Docker Desktop (WSL 2), Node.js LTS, Git, Postman (hoặc curl)
- Kiểm tra: `docker --version`, `docker compose version`, `node -v`, `npm -v`

## 2. Configuration

```powershell
cd infra
copy .env.example .env
# Sửa .env nếu cần. KHÔNG commit mật khẩu thật.
```

Các biến: `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`,
`RABBITMQ_USER`, `RABBITMQ_PASSWORD`.

## 3. Start infrastructure & services

**Cách A — toàn bộ trên Docker (khuyến nghị):**

```powershell
cd infra
docker compose up -d --build
docker compose ps          # postgres/rabbitmq Healthy, 6 API + gateway Started
docker compose logs -f order-process   # xem log, Ctrl+C để thoát
```

**Cách B — API chạy trên host, hạ tầng trên Docker:**

```powershell
cd infra
docker compose -f docker-compose.host.yml up -d
# Mỗi service 1 terminal (copy services/*/.env.example -> .env trước):
cd ..\services\wms-system; npm install; npm start       # cổng 3001
cd ..\services\crm-system; npm install; npm start       # cổng 3002
cd ..\services\tms-system; npm install; npm start       # cổng 3003
cd ..\services\order-process; npm install; npm start    # cổng 3004
```

Địa chỉ:
- Gateway: http://localhost:8080
- Dashboard giám sát: http://localhost:3000
- AI Service: http://localhost:3005
- RabbitMQ Management: http://localhost:15672
- PostgreSQL: localhost:5433 (đổi từ 5432 trong guide để tránh đụng Postgres local)

## 4. Test

```powershell
cd tests
npm install
node test.js
```

Tự động: TC00 (JWT), TC01–TC06, TC08 + Rate Limiting. TC07 (broker ngừng) làm tay theo
`docs/test-report/TEST-REPORT.md`. Postman collection: `tests/postman/`.

Dữ liệu mẫu: `SKU-001` tồn 20 giá 150.000đ, `SKU-002` tồn 5 giá 80.000đ,
khách `CUS-001` 0 điểm. `test.js` tự reset dữ liệu trước khi chạy.

## 5. Stop / reset

```powershell
cd infra
docker compose down          # dừng, giữ dữ liệu
docker compose down -v       # CẢNH BÁO: xóa hết dữ liệu demo, khởi tạo lại từ đầu
```

## 6. Troubleshooting

| Hiện tượng | Cách xử lý |
|---|---|
| Port đã dùng | `netstat -ano \| findstr :8080` rồi dừng app chiếm cổng |
| Postgres báo sai password | volume cũ còn user cũ: `docker compose down -v` rồi up lại |
| Nginx 502 | API chưa chạy: `docker compose logs wms-system` |
| `error getting credentials - err: exec: "docker-credential-desktop"` | Xóa dòng `"credsStore": "desktop",` trong `%USERPROFILE%\.docker\config.json` rồi chạy lại |
| Queue không có message | kiểm tra exchange `retail.events`, routing key `order.created` trên RabbitMQ Management |
| Message vào DLQ | xem queue `*.dlq` trên RabbitMQ Management, đọc log service |
| API trả 401 | thiếu/sai/hết hạn token: đăng nhập lại ở `POST /api/auth/login` (admin/admin123) rồi gọi kèm header `Authorization: Bearer <token>` |

## 7. Cấu trúc thư mục

```
infra/            docker-compose.yml (+ bản host), nginx, postgres init, .env.example
services/         order-process, wms-system, crm-system, tms-system, auth-service, dashboard, ai-service (mỗi service: package.json, server.js, Dockerfile, .env.example, README.md)
tests/            test.js (TC00–TC08), postman collection
docs/             architecture (sơ đồ Hình 1 từ file), requirements (phân tích/API contract/event schema/mô hình dữ liệu), test-report (mẫu Bảng 07)
```

## 8. Điểm khác guide (ghi rõ để bảo vệ khi hỏi)

- PostgreSQL host port **5433** thay vì 5432 (tránh đụng Postgres local).
- Thêm **rate limiting 100 req/phút** trên Nginx (guide yêu cầu Gateway có rate limiting).
- Quy ước điểm thưởng: **1000đ = 1 điểm** (guide không quy định công thức).
- Endpoint `/test/*` chỉ bật khi `ALLOW_TEST_ENDPOINTS=true` (phục vụ TC05/TC06, tắt ở môi trường thật).
- Bước 4 dùng `POST /inventory/reserve` trừ kho ngay bằng conditional update
  (chống bán vượt khi nhiều đơn đồng thời) thay cho kiểm tra-rồi-trừ; consumer
  WMS chỉ xác nhận giữ hàng.
- **Saga compensation:** khi consumer WMS phát hiện mất giữ hàng ở bước 6, phát
  `order.failed`; CRM thu hồi điểm đã cộng, TMS hủy vận đơn đã tạo, chống race
  2 chiều bằng `reversed_orders` / `cancelled_orders`.

## 9. Dashboard giám sát (Case Study 04)

Service `dashboard` (cổng 3000) hiển thị sức khỏe hệ thống, số liệu đơn hàng,
hàng đợi RabbitMQ/DLQ và cho phép bấm nút kích hoạt các kịch bản kiểm thử
(tạo đơn, gửi dồn request xem rate limit, dừng/bật lại TMS, AI chuyển đổi).
Xem chi tiết trong `services/dashboard/README.md`. Nút AI chuyển đổi gọi
service `ai-service` (cổng 3005): mặc định chạy bằng bảng ánh xạ, bật LLM
(Ollama local hoặc API tương thích OpenAI) theo hướng dẫn trong
`services/ai-service/README.md`.

## 10. Bảo mật JWT (Case Study 03, mục 3.2)

Mọi request `/api/*` qua gateway phải kèm JWT hợp lệ trong header
`Authorization: Bearer <token>`, trừ `POST /api/auth/login` và các
`/health`. Gateway kiểm tra token bằng nginx `auth_request` tới service
`auth-service` (cổng 3006, nội bộ). Các service tự kiểm tra lại token
nên gọi thẳng vào service cũng phải có token.

Lấy token:

```powershell
curl -X POST http://localhost:8080/api/auth/login -H "Content-Type: application/json" -d '{\"username\":\"admin\",\"password\":\"admin123\"}'
```

Tài khoản demo duy nhất: `admin` / `admin123` (đổi trong `.env` qua
`AUTH_ADMIN_USER` / `AUTH_ADMIN_PASSWORD`). Token HS256, hết hạn sau
1 giờ, đăng nhập lại để lấy token mới. Secret ký token là `JWT_SECRET`
trong `.env`, phải giống ở mọi service.

Giao tiếp service-to-service: order-process tự ký JWT (role `service`)
khi gọi WMS giữ/nhả hàng, WMS kiểm tra như mọi token khác — không dùng
API key riêng. `test.js` tự đăng nhập lấy token và có 4 check TC00
(không token → 401, token sai → 401, sai mật khẩu → 401, token đúng → 200).

## 11. AI hỗ trợ kiểm thử và vận hành (Case Study 4.2)

Hai script Python trong `scripts/aiops/` (chỉ dùng thư viện chuẩn, xem
`scripts/aiops/README.md`). Cả hai đều dùng Ollama local (llama3.2).

- `testgen.py`: đọc `docs/api/openapi.json` (mô tả đúng API thật qua gateway),
  nhờ LLM sinh Postman Collection v2.1 ra
  `tests/postman/IS-CaseStudy02-AI-Generated.postman_collection.json`.
  Chạy: `python scripts/aiops/testgen.py`
- `aiops.py`: đọc 20 dòng log gần nhất của một container rồi nhờ LLM phân
  tích nguyên nhân và gợi ý cách khắc phục. Chạy:
  `python scripts/aiops/aiops.py` (mặc định container `cs02-tms`).

Nếu LLM không trả lời được, cả hai script đều có phương án dự phòng theo quy
tắc và ghi rõ trong kết quả (testgen ghi "rule-fallback" vào collection,
aiops ghi "chẩn đoán theo quy tắc") — kết quả do LLM sinh luôn được kiểm tra
lại bằng code trước khi dùng.
