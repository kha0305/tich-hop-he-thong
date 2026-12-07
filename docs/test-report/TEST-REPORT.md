# Báo cáo Kiểm thử Tổng hợp — ABC Retail Omnichannel Integration (Case Study 02–04)

## 1. Phạm vi và Môi trường kiểm thử
- **Hạ tầng Docker Compose (`9/9` container `healthy`):** `abc-postgres` (`postgres:15-alpine`, 4 logical DBs), `abc-rabbitmq` (`rabbitmq:3-management-alpine`), `abc-kong-gateway` (`kong:3.7` DB-less cổng `8000`), `abc-integration-service` (`4000`), `abc-mock-wms` (`8001`), `abc-mock-crm` (`8002`), `abc-mock-tms` (`8003`), `abc-ai-service` (`8004`), `abc-dashboard-service` (`3000`).
- **Bộ kiểm thử đã chạy sau chỉnh sửa cuối cùng:**
  - `python -m unittest discover -s tests -v` với `RUN_E2E=1`: **18/18 tests PASS** (`9.292s`, chạy cùng `GEMINI_API_KEY` thật).
  - Kiểm thử trình duyệt thật Chrome headless (Selenium) trên `http://localhost:3000`: đạt ở cả desktop (`1440x900`) và mobile (`375x812`), `0` lỗi console mức `SEVERE`, `0` lỗi tràn ngang.
  - Xác nhận gọi **Gemini API thật (`gemini-3-flash-preview`)**: `POST /api/v1/ai/map-pos` trả `mapping_source: "gemini"` (`2305ms`), `scripts/aiops/aiops.py` trả `source: "gemini"` phân tích log tiếng Việt chi tiết; `scripts/aiops/testgen.py` sinh `16` items Postman hợp lệ.

## 2. Bảng kết quả theo 5 Kịch bản (Scenarios) và Kiểm thử Nền tảng

| Hạng mục / Kịch bản | Điều kiện & Dữ liệu kiểm thử | Kết quả mong đợi | Kết quả thực tế quan sát | Trạng thái |
|---|---|---|---|---|
| **Auth & Security (JWT + X-API-Key)** | Gọi Kong `/api/v1/products/SKU-ITEM-A/stock` không token; gọi sai secret; gọi đúng secret; gọi trực tiếp WMS thiếu `X-API-Key` | Thiếu JWT -> `401`; sai secret -> `401`; đúng secret -> `200`; thiếu `X-API-Key` -> `403` | Đạt đúng mã trạng thái `401`, `200`, `403` trong unit tests và E2E thật | PASS |
| **Scenario 1: Order Placement & Concurrency** | Đặt đơn `ORD-E2E-CS04-01` (`SKU-ITEM-A`, qty `2`); gửi đồng thời `10` đơn x `5` trên `SKU123` (tồn `30`) | Đơn hợp lệ trả `202`, đồng bộ `CONFIRMED`; đồng thời đúng `6` đơn `202` và `4` đơn `409 INSUFFICIENT_STOCK` | Trả `202 -> CONFIRMED`; kiểm thử đồng thời đạt đúng `6` `202` và `4` `409`, tồn kho về `0` | PASS |
| **Broker Failure & Compensation** | Giả lập RabbitMQ lỗi khi publish `POST /api/v1/orders` | Trả `503 BROKER_UNAVAILABLE`, nhả hàng WMS và đánh đơn `FAILED` | Unit test xác nhận gọi `/release`, cập nhật `FAILED` và trả `503` | PASS |
| **Scenario 2: Real-time Stock & Rate Limiting** | Tra cứu `SKU-ITEM-A` qua Kong; bắn dồn `50` request qua Dashboard (`POST /api/scenarios/spam-stock`) | Tra cứu `< 200ms`; gửi dồn bị Kong chặn trả `429` | Phản hồi đơn lẻ `48.4ms`; bắn dồn 50 request ghi nhận `429 Too Many Requests` | PASS |
| **Scenario 3: Retry 3 lần & Dead Letter Queue** | Kích hoạt lỗi TMS (`POST /api/scenarios/trigger-dlq`), đặt đơn mới và đọc `GET /api/scenarios/dlq-peek` | Consumer retry `3` lần (`x-retry`), đẩy sang `q.dlq.orders`, xem được payload | Tin nhắn vào `q.dlq.orders` sau `3` lần retry, Dashboard đọc được chi tiết mà không mất message | PASS |
| **Scenario 4: AI Data Mapping & AIOps** | Gửi JSON `{"MA_SP":"SKU123","SOLUONG":5,"GIABAN":"150.000"}` và XML qua Kong & Dashboard; thiếu trường bắt buộc | Chuẩn hóa về `{"sku":"SKU123","quantity":5,"unitPrice":150000}`; thiếu trường -> `422` | Đạt `200` đúng Canonical JSON qua Kong và Dashboard; thiếu trường trả `422 AI_MAPPING_UNPARSEABLE`; `testgen.py` & `aiops.py` chạy đạt | PASS |
| **Scenario 5: Docker Compose & CEO Dashboard UI** | Kiểm tra `docker compose ps`; mở `http://localhost:3000` trên Chrome headless (`1440x900` và `375x812`) | `9/9` container `healthy`; SSE `3s` hoạt động; bấm nút đặt hàng, AI convert, xem DLQ không lỗi | `9/9` container `healthy`; SSE `SSE LIVE (3s)`; `6` services online, `9` containers hiển thị; `0` lỗi console `SEVERE`; không tràn ngang | PASS |

## 3. Lỗi đã phát hiện và khắc phục trong quá trình kiểm thử
1. **Thanh `<header>` cố định (`sticky top-0`) che nút trên Dashboard khi cuộn trang:** Đã bỏ `sticky top-0 z-20 backdrop-blur` tại [index.html](file:///D:/Do-an/Tich%20Hop%20He%20Thong/src/dashboard-service/app/static/index.html#L11), kiểm tra lại trên Chrome headless click thành công.
2. **Lỗi 404 `/favicon.ico` trên console trình duyệt:** Đã thêm `<link rel="icon" href="data:," />` tại [index.html](file:///D:/Do-an/Tich%20Hop%20He%20Thong/src/dashboard-service/app/static/index.html#L7), kiểm tra lại `SEVERE_CONSOLE_ERRORS = 0`.
3. **Lỗi `gemini-2.0-flash` trả `404` và `_load_env_key` không cách ly `os.environ` rỗng:** Đã cập nhật model mặc định sang `gemini-3-flash-preview` trong [mapper.py](file:///D:/Do-an/Tich%20Hop%20He%20Thong/src/ai-service/app/mapper.py#L30), tăng timeout và sửa `if key in os.environ:` trong `scripts/aiops/`.
