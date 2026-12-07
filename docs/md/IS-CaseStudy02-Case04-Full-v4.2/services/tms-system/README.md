<!-- Nguồn trong zip: services/tms-system/README.md -->

# TMS System API (cổng 3003)
Quản lý vận đơn giao hàng.
## Chạy
Docker: tự chạy trong `docker compose up -d --build` (thư mục infra).
Host: `npm install` rồi `npm start` (copy `.env.example` thành `.env` trước).
## Biến môi trường
`PORT`, `PGHOST`, `PGUSER`, `PGPASSWORD`, `PGDATABASE` (tms_db), `RABBITMQ_URL`.
## Endpoint
- `GET /health`
- `POST /shipments` `{orderId,customerId,address}` → 201 | 200 (đã tồn tại)
- `GET /shipments/:orderId` → `{shipmentId,status}` | 404
## Kiểm thử
Consumer `tms.order-created`: tạo vận đơn `PENDING_PICKUP` (idempotent); consumer `tms.order-failed`: hủy vận đơn (saga), chống race 2 chiều bằng `cancelled_orders`.
