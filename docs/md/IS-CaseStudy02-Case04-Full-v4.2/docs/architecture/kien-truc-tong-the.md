<!-- Nguồn trong zip: docs/architecture/kien-truc-tong-the.md -->

# Kiến trúc tổng thể — Case Study 02
Sơ đồ dưới là **Hình 1 trích nguyên từ file hướng dẫn triển khai chi tiết
Case Study 02** (không vẽ lại, không sửa).

![Hình 1. Kiến trúc tổng thể cho hệ thống tích hợp](07-hinh-1-trong-file-pdf-moi.png)

## Mô tả các lớp
- **Clients**: POS / E-commerce / Mobile, gọi qua HTTP/HTTPS.
- **Layer 1 — Global API Gateway** (Nginx; file gốc ghi Kong/APISIX/Nginx):
  một điểm truy cập duy nhất, làm security, rate limiting (100 req/phút/IP),
  routing. Triển khai ở cổng **8080**.
- **Layer 2 — Experience APIs** (Web API / Mobile API) và **Process APIs**
  (Order / Inventory Engine): Experience API chuyển tiếp request sang Process API.
- **Integration Layer (EDA)**: Event Broker RabbitMQ (topic exchange
  `retail.events`; file gốc ghi RabbitMQ/Kafka). Các sự kiện:
  `order.created` | `payment.completed` | `inventory.updated`
  (triển khai dùng `order.created` và `order.failed` cho saga).
- **Layer 3 — Process APIs** (Orchestration & Logic) và **System APIs**
  (Adapters cho hệ thống cũ).
- **Hệ thống lõi**: CRM Service (Customer/Pts), WMS Service (Inventory),
  CRM Service (Shipping), POP System (Retail) — giữ đúng tên trong file gốc.

## Luồng đồng bộ (Synchronous)
Tra cứu tồn kho thời gian thực:
Client → Gateway → Process API (Order Process) → `POST /inventory/reserve`
tới WMS System API → trả kết quả trực tiếp. Giữ hàng dùng conditional update
nên không bán vượt tồn kho.

## Luồng bất đồng bộ (Asynchronous) — Order Flow 6 bước
1. Client gửi tạo đơn đến API Gateway.
2. Gateway xác thực, rate limiting, routing tới Experience API.
3. Experience API chuyển tiếp tới Process API (Order Process Service).
4. Order Process Service giữ hàng đồng bộ qua WMS System API.
5. Đủ hàng: publish `order.created` vào RabbitMQ và trả **202 Accepted** ngay.
6. RabbitMQ điều phối tới consumer: WMS xác nhận trừ kho, CRM cộng điểm,
   TMS tạo vận đơn. Thất bại → `order.failed` → saga thu hồi (xem 03-event-schema.md).

## Ánh xạ sơ đồ → triển khai
| Thành phần trong sơ đồ | Triển khai |
|---|---|
| Global API Gateway | `infra/nginx/nginx.conf` (Nginx, cổng 8080) |
| Process API (Order) | `services/order-process` (cổng 3004) |
| System API WMS/CRM/TMS | `services/wms-system` (3001), `crm-system` (3002), `tms-system` (3003) |
| Event Broker | RabbitMQ, exchange `retail.events` (topic) |
| Database | PostgreSQL 16, 4 database logic |
