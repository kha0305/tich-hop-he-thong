# Kế hoạch triển khai — Case Study 04 (Chờ người dùng duyệt)

## 1. Cấu trúc thay đổi dự kiến

### Tạo mới
1. **`src/ai-service/`**:
   - `Dockerfile`, `requirements.txt` (`fastapi`, `uvicorn`, `httpx`, `pydantic`)
   - `app/__init__.py`, `app/mapper.py` (chuẩn hóa JSON/XML dùng `xml.etree.ElementTree`, parse số tiền VNĐ kiểu `"150.000"`, gọi Gemini API qua REST `httpx` với timeout `5s` + fallback bảng ánh xạ + validate schema trả `422`), `app/main.py` (`/health`, `GET /api/v1/ai/mapping`, `POST /api/v1/ai/map-pos`).
2. **`src/dashboard-service/`**:
   - `Dockerfile`, `requirements.txt` (`fastapi`, `uvicorn`, `httpx`)
   - `app/__init__.py`, `app/clients.py` (đọc Docker Engine qua Unix socket `/var/run/docker.sock` dùng `httpx.HTTPTransport(uds=...)`, đọc RabbitMQ Management API `/api/queues` + peek DLQ, đọc stats/order/WMS/CRM/TMS, kích hoạt kịch bản).
   - `app/main.py` (`/health`, `/`, `/api/snapshot`, `/api/events` SSE 3s, `/api/scenarios/{create-order,spam-stock,tms-toggle,trigger-dlq,dlq-peek,ai-convert,reset-demo}`).
   - Bổ sung chế độ mô phỏng lỗi xử lý cho `mock-tms` (khi bật biến môi trường test hoặc cờ lỗi tạm thời) để minh họa đủ **cả 2 tình huống Scenario 3**: (a) dừng container `abc-mock-tms` thấy message nằm chờ an toàn trên queue, và (b) consumer `mock-tms` gặp lỗi downstream -> retry `3` lần -> đẩy message thật vào `q.dlq.orders` để Dashboard cảnh báo đỏ và xem chi tiết.
   - `app/static/index.html` (HTML + TailwindCSS CDN + Chart.js CDN, không dùng emoji, hỗ trợ desktop & mobile, hiển thị trạng thái container, biểu đồ đơn hàng/rate-limit, bảng queue & DLQ modal, công cụ test AI Data Mapping).
3. **`scripts/aiops/`**:
   - `testgen.py` (đọc `docs/api/openapi.yaml`, gọi Gemini REST API hoặc rule-fallback sinh Postman Collection v2.1 tại `postman/ai-generated.postman_collection.json`).
   - `aiops.py` (đọc `docker logs --tail N <container>` hoặc `--file`, gọi Gemini REST API hoặc rule-fallback chẩn đoán nguyên nhân & cách sửa).
4. **Kiểm thử & Báo cáo:**
   - `tests/test_case_study_04_services.py` (unit tests cho `ai-service`, `dashboard-service`, `scripts/aiops/`).
   - `tests/test_e2e_docker.py` (chạy kiểm thử đầu cuối trên Docker Stack thật cho Scenarios 1–5 + Concurrency).
   - `docs/test-report/TEST-REPORT.md` (Báo cáo kiểm thử tổng hợp đầy đủ bằng chứng thật).

### Chỉnh sửa
1. **`infra/kong/kong.yml.template`**:
   - Thêm service `ai-service` (`http://ai-service:8004`) và route `/api/v1/ai` (JWT + Rate Limiting).
2. **`docker-compose.yml`**:
   - Thêm 2 service mới `ai-service` (cổng `8004`) và `dashboard-service` (cổng `3000`, mount `/var/run/docker.sock:/var/run/docker.sock`) kèm `healthcheck` thật và `depends_on` `condition: service_healthy`.
3. **`postman/integration-project.postman_collection.json` & `README.md`**:
   - Cập nhật endpoint `GET /api/v1/ai/mapping` và hướng dẫn chạy Dashboard + AIOps.

## 2. Lưu ý và câu hỏi làm rõ trước khi code (Clarify)
1. **Docker Socket trên Windows:** Khi mount `/var/run/docker.sock` vào container Linux (`dashboard-service`), container có quyền đọc trạng thái và dừng/bật riêng container `abc-mock-tms` cho kịch bản 3. Bạn có đồng ý giữ cơ chế này trên `dashboard-service` không?
2. **Gemini API Key:** Hiện `.env` đang để trống `GEMINI_API_KEY`. Bạn muốn chạy test trước bằng chế độ fallback nội bộ (không cần key), hay bạn sẽ điền `GEMINI_API_KEY` riêng vào `.env` sau?
3. **Đổi quy đổi điểm CRM (`10.000đ = 1 điểm` hay `1.000đ = 1 điểm`):** Giữ nguyên `10.000đ = 1 điểm` như thiết kế ban đầu của mình hay đổi sang `1.000đ = 1 điểm` cho chẵn?
