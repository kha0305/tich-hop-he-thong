# Đặc tả yêu cầu — Case Study 03: Hạ tầng Container và Các Microservices Nền tảng

## 1. Constitution
Tuân thủ [GEMINI.md](../../GEMINI.md) và thiết kế đã chốt tại [spec.md](../001-case-study-02/spec.md):
- Mọi service chỉ truy cập duy nhất database logic của mình (`order_db`, `wms_db`, `crm_db`, `tms_db`), không truy vấn chéo DB.
- Giao tiếp liên service qua DNS mạng nội bộ `integration-net`, có `timeout`, retry giới hạn và `X-API-Key` ở System APIs.
- Cấu trúc lỗi trả về thống nhất (`error_code`, `message`, `timestamp` UTC ISO 8601 `Z`, `trace_id`), tiền tệ dùng số nguyên VNĐ.
- Không hard-code bí mật hay đóng gói file `.env` vào Docker image; mọi biến cấu hình khai báo mẫu trong `.env.example`.

## 2. Phạm vi Case Study 03 (Containerization & Infrastructure Setup)
Theo [huong-dan-them.md](../../docs/md/huong-dan-them.md#L23-L32):
- Xây dựng mã nguồn 4 Microservices nền tảng bằng Python FastAPI:
  - `integration-service`: `/health`, `/api/v1/auth/token`, `/api/v1/products/{sku}/stock`, `/api/v1/orders`, `/api/v1/orders/{order_id}`.
  - `mock-wms`: `/health`, `GET /api/v1/wms/inventory/{sku}`, consumer RabbitMQ `q.wms.inventory-update`.
  - `mock-crm`: `/health`, `PUT /api/v1/crm/customers/{customer_id}/points`, consumer RabbitMQ `q.crm.points-add`.
  - `mock-tms`: `/health`, `POST /api/v1/tms/shipments`, consumer RabbitMQ `q.tms.shipment-create`.
- Viết `Dockerfile` riêng cho từng service trong `src/<ten-service>/`.
- Cấu hình **PostgreSQL** (`infra/postgres/init.sql` tạo 4 database + user riêng + dữ liệu mẫu), **RabbitMQ** (Topic Exchange `abc.orders`, Dead Letter Exchange `dlx.orders`, queues + `q.dlq.orders`), và **Kong API Gateway** (`infra/kong/kong.yml` chế độ DB-less với JWT + Rate Limiting + Correlation ID).
- Hoàn thiện `docker-compose.yml` và `.env.example` với `healthcheck` thật cho mọi container.
- Kiểm tra kết nối giữa các container và chạy unit tests xác minh logic dịch vụ.

## 3. Tiêu chí nghiệm thu (Acceptance Criteria)
1. **AC-01:** `docker compose config` hợp lệ, không còn lỗi cú pháp hoặc thiếu biến.
2. **AC-02:** Tất cả `Dockerfile` cho 4 services tự build được, không đóng gói file `.env` hoặc cache tạm.
3. **AC-03:** Toàn bộ 7 containers (`postgres`, `rabbitmq`, `kong-gateway`, `integration-service`, `mock-wms`, `mock-crm`, `mock-tms`) khởi động đạt trạng thái `healthy` qua `docker compose up -d --build`.
4. **AC-04:** Xác minh kết nối liên container thành công: lấy JWT qua Kong Gateway, tra cứu tồn kho `SKU-ITEM-A` từ `mock-wms` (`< 200ms`), gửi đơn hàng `POST /api/v1/orders` nhận `202 Accepted` và dữ liệu tự đồng bộ sang `wms_db`, `crm_db`, `tms_db` qua RabbitMQ.
5. **AC-05:** Unit tests cho 4 services chạy đạt 100%, rà soát không vi phạm 16 họ bug.

## 4. Ngoài phạm vi Case Study 03 (chuyển sang Case Study 04)
- Logic retry 3 lần chi tiết khi dừng container `mock-tms` kèm giao diện xem DLQ, Batch Sync `00:00`, AI Data Mapping / AIOps (`ai-service`) và CEO Monitoring Dashboard (`dashboard-service` cổng `3000`) sẽ triển khai ở **Case Study 04**.
