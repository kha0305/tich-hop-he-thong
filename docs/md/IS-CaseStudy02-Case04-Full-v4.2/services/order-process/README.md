<!-- Nguồn trong zip: services/order-process/README.md -->

# Order Process API (cổng 3004)
Điều phối quy trình tạo đơn hàng (Process API).
## Chạy
Docker: tự chạy trong `docker compose up -d --build` (thư mục infra).
Host: `npm install` rồi `npm start` (copy `.env.example` thành `.env` trước).
## Biến môi trường
`PORT`, `PGHOST`, `PGUSER`, `PGPASSWORD`, `PGDATABASE` (order_db), `RABBITMQ_URL`, `WMS_URL`, `CRM_URL`, `TMS_URL`.
## Endpoint
- `GET /health`
- `POST /orders` `{customerId,items:[{sku,quantity}],shippingAddress?}` → 202 `{orderId,status:PROCESSING,totalAmount,correlationId}` | 400 | 404 (SKU lạ) | 409 (hết hàng) | 503 (broker lỗi: không báo thành công giả, tự nhả hàng)
- `GET /orders/:id` → đơn + trạng thái tổng hợp (PROCESSING/CONFIRMED/FAILED) từ 3 System API
## Luồng
Validate → `POST /inventory/reserve` từng SKU (đồng bộ) → lưu đơn → publish `order.created` (publisher confirm) → 202 ngay.
Consumer `order.order-failed`: đánh đơn FAILED khi WMS báo mất giữ hàng.
