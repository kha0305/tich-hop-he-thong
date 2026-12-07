# Đặc tả yêu cầu — Case Study 04: Chức năng Tích hợp Nâng cao, AI và Dashboard Giám sát

## 1. Constitution
Tuân thủ [GEMINI.md](../../GEMINI.md) và các quyết định kỹ thuật đã chốt:
- API Gateway: **Kong Gateway 3.7** (DB-less declarative `kong.yml.template`, JWT + Rate Limiting + Correlation ID).
- Message Broker: **RabbitMQ** (`abc.orders`, `dlx.orders`, retry tối đa `3` lần qua `x-retry` rồi đẩy vào `q.dlq.orders`).
- Backend & Scripts: **Python 3.11+ (FastAPI)** cho `ai-service`, `dashboard-service` và scripts AIOps trong `scripts/aiops/`.
- Frontend CEO Dashboard: **HTML + TailwindCSS + Chart.js** (không dùng emoji, tiếng Việt có dấu đầy đủ), kết nối **SSE** cập nhật mỗi `3` giây.
- AI / LLM: **Gemini API (Free Tier)** khi có `GEMINI_API_KEY`, bắt buộc có chế độ **fallback nội bộ theo quy tắc** và kiểm tra schema đầu ra (`422` nếu dữ liệu không hợp lệ).

## 2. Phạm vi Case Study 04
Theo [huong-dan-them.md](../../docs/md/huong-dan-them.md#L33-L43) và [Case Study for System Integration.md](../../docs/md/Case%20Study%20for%20System%20Integration.md#L250-L430):
1. **AI Data Mapping Service (`src/ai-service/`, cổng `8004`, định tuyến qua Kong `/api/v1/ai/map-pos`):**
   - Nhận payload POS cũ dạng JSON hoặc XML phẳng (ví dụ `{"MA_SP": "SKU123", "SOLUONG": 5, "GIABAN": "150.000"}` hoặc XML tương đương).
   - Chuẩn hóa sang Canonical Data Model: `{"sku", "quantity", "unitPrice", "productName?"}` kèm `mapping_source` (`gemini` hoặc `rule-fallback`), `warnings`, `processing_ms`.
   - Kiểm tra chặt chẽ schema đầu ra (thiếu `sku`, `quantity < 1` hoặc không phải số nguyên, `unitPrice < 0` -> trả `422 AI_MAPPING_UNPARSEABLE`).
2. **CEO Monitoring & Testing Dashboard (`src/dashboard-service/`, cổng `3000`):**
   - **Giám sát thời gian thực (SSE mỗi `3s`):**
     - Trạng thái `healthy`/Up/Down của toàn bộ container (`abc-*`) qua Docker Engine Socket (`/var/run/docker.sock`) và kiểm tra `/health` HTTP trực tiếp tới từng service + Kong Gateway.
     - Số liệu đơn hàng (`ACCEPTED`, `CONFIRMED`, `FAILED`, biểu đồ đơn hàng theo phút bằng Chart.js) từ `GET /api/v1/orders/stats`, tồn kho WMS và điểm CRM mẫu.
     - Trạng thái các queue RabbitMQ (`q.wms.inventory-update`, `q.crm.points-add`, `q.tms.shipment-create`, `q.dlq.orders`) qua RabbitMQ Management API (`/api/queues`), kèm chức năng xem nội dung message trong `q.dlq.orders` không làm mất message (`ackmode=ack_requeue_true`).
   - **Bảng điều khiển kích hoạt 5 Kịch bản Demo:**
     - Scenario 1: Tạo đơn hàng chuẩn qua Kong Gateway -> theo dõi đồng bộ sang `CONFIRMED`.
     - Scenario 2: Bắn dồn `50` request tra cứu tồn kho qua Kong -> hiển thị thống kê số lượng `200 OK` vs `429 Too Many Requests` trên biểu đồ.
     - Scenario 3: Dừng/bật lại container `abc-mock-tms` qua Docker Socket -> tạo đơn kích hoạt retry `3` lần -> quan sát cảnh báo đỏ trên `q.dlq.orders` và xem chi tiết message lỗi.
     - Scenario 4: Dán payload POS JSON/XML cũ và bấm chuyển đổi qua `ai-service`.
     - Scenario 5: Hiển thị lưới trạng thái toàn bộ container trong `docker-compose.yml`.
3. **AI hỗ trợ kiểm thử và vận hành (`scripts/aiops/`):**
   - `scripts/aiops/testgen.py`: đọc `docs/api/openapi.yaml`, dùng Gemini API (hoặc fallback theo quy tắc) sinh bộ kiểm thử Postman tại `postman/ai-generated.postman_collection.json`.
   - `scripts/aiops/aiops.py`: đọc `N` dòng log gần nhất của một container (`docker logs` hoặc file log), dùng Gemini API (hoặc fallback chẩn đoán theo từ khóa) đưa ra nguyên nhân và hướng khắc phục.
4. **Kiểm thử End-to-End & Báo cáo kiểm thử:**
   - Bộ test tự động `tests/test_case_study_04_services.py` (unit tests cho `ai-service`, `dashboard-service`, `aiops`) và `tests/test_e2e_docker.py` (chạy thật qua Kong `8000` đủ 5 Scenarios + Concurrency).
   - Tài liệu báo cáo `docs/test-report/TEST-REPORT.md`.

## 3. Tiêu chí nghiệm thu (Acceptance Criteria)
1. **AC-01:** `POST /api/v1/ai/map-pos` qua Kong (`8000`) chuyển đổi đúng cả JSON lẫn XML mẫu về `{"sku": "SKU123", "quantity": 5, "unitPrice": 150000}`, trả `422` khi thiếu trường bắt buộc, tự fallback khi chưa có `GEMINI_API_KEY`.
2. **AC-02:** CEO Dashboard mở tại `http://localhost:3000`, cập nhật SSE `3s` ổn định, không có lỗi console/JS và hiển thị đúng trạng thái container, biểu đồ đơn hàng, hàng đợi RabbitMQ/DLQ.
3. **AC-03:** Bấm nút trên Dashboard chạy được đủ 5 kịch bản: đặt đơn `202 -> CONFIRMED`, spam 50 request thấy `429`, dừng `abc-mock-tms` thấy message vào `q.dlq.orders` và xem được chi tiết message, chuyển đổi AI Mapping, và cập nhật đèn `OFFLINE/ONLINE` khi tắt/bật container.
4. **AC-04:** `scripts/aiops/testgen.py` và `scripts/aiops/aiops.py` chạy thành công ở cả chế độ fallback (không cần API key) lẫn khi có `GEMINI_API_KEY`.
5. **AC-05:** Toàn bộ `9` container trong `docker-compose.yml` đạt trạng thái `healthy`, toàn bộ unit test + E2E test đạt `100%` và ghi nhận đầy đủ vào `docs/test-report/TEST-REPORT.md`.
