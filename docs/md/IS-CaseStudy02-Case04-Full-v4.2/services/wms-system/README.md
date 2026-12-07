<!-- Nguồn trong zip: services/wms-system/README.md -->

# WMS System API (cổng 3001)
Quản lý tồn kho kho trung tâm.
## Chạy
Docker: tự chạy trong `docker compose up -d --build` (thư mục infra).
Host: `npm install` rồi `npm start` (copy `.env.example` thành `.env` trước).
## Biến môi trường
`PORT`, `PGHOST`, `PGUSER`, `PGPASSWORD`, `PGDATABASE` (wms_db), `RABBITMQ_URL`.
## Endpoint
- `GET /health`
- `GET /inventory/:sku` → 200 `{sku,name,available,price}` | 404
- `POST /inventory/reserve` `{orderId,sku,quantity}` → 200 `{reserved:true,available,price}` | 404 | 409 (conditional update, chống bán vượt)
- `POST /inventory/release` `{orderId}` → nhả hàng đã giữ
- `GET /reservations/:orderId`
## Kiểm thử
`curl http://localhost:8080/api/wms/inventory/SKU-001` (qua Gateway).
Consumer `wms.order-created`: xác nhận giữ hàng (idempotent qua `processed_events`); không thấy giữ hàng thì phát `order.failed`.
