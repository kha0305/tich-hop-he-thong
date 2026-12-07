<!-- Nguồn trong zip: docs/requirements/04-mo-hinh-du-lieu.md -->

# Mô hình dữ liệu — Case Study 02
PostgreSQL 16, một instance, 4 database logic (Database per Service mức logic).
Xem script đầy đủ ở `infra/postgres/init/01-init.sql`.

## wms_db — tồn kho
- `inventory(sku PK, name, available INT CHECK >= 0, price)` — tồn kho trung tâm.
- `reservations(id, order_id, sku, quantity, status)` — giữ hàng: RESERVED/CONFIRMED/RELEASED.
- `processed_events(event_id PK, processed_at)` — chống xử lý trùng.

## crm_db — khách hàng
- `customers(id PK, name, points INT CHECK >= 0)`.
- `loyalty_ledger(id, customer_id, order_id UNIQUE, points, created_at)` — `UNIQUE(order_id)` chống cộng điểm trùng.
- `reversed_orders(order_id PK, reversed_at)` — đơn đã thu hồi điểm (saga).
- `processed_events(event_id PK, processed_at)`.

## tms_db — vận đơn
- `shipments(id, order_id UNIQUE, customer_id, address, status)` — `UNIQUE(order_id)` chống tạo 2 vận đơn; status: PENDING_PICKUP/CANCELLED.
- `cancelled_orders(order_id PK, cancelled_at)` — đơn đã hủy vận đơn (saga).
- `processed_events(event_id PK, processed_at)`.

## order_db — đơn hàng
- `orders(order_id PK, customer_id, items JSONB, total_amount, status, correlation_id, created_at)` — status: PROCESSING/CONFIRMED(suy ra)/FAILED.
- `processed_events(event_id PK, processed_at)`.

## Dữ liệu mẫu (seed)
- `SKU-001` "Áo thun nam": tồn 20, giá 150.000đ. `SKU-002` "Quần jean": tồn 5, giá 80.000đ.
- Khách `CUS-001` "Nguyễn Văn A": 0 điểm.

## Quy tắc truy cập
Order Process API **không** đọc trực tiếp bảng của WMS/CRM/TMS; muốn biết trạng
thái thì gọi API của service sở hữu dữ liệu (`/reservations/:orderId`,
`/loyalty/orders/:orderId`, `/shipments/:orderId`).
