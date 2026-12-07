<!-- Nguồn trong zip: docs/requirements/03-event-schema.md -->

# Event Schema — Case Study 02
Broker: RabbitMQ. Exchange `retail.events` (topic, durable). DLX `retail.dlx` (direct).

## Cấu trúc sự kiện (hợp đồng chung)
```json
{
  "eventId": "evt-duy-nhat",
  "eventType": "order.created",
  "occurredAt": "2026-11-01T08:00:00+07:00",
  "correlationId": "req-duy-nhat",
  "data": {
    "orderId": "ORD-10001",
    "customerId": "CUS-001",
    "items": [{ "sku": "SKU-001", "quantity": 2, "unitPrice": 150000 }],
    "totalAmount": 300000,
    "shippingAddress": "123 Nguyễn Trãi, Q.1, TP.HCM"
  }
}
```
`shippingAddress` là trường mở rộng thêm (nullable). Sự kiện `order.failed`
dùng cùng khung, `data = {orderId, reason}` (ví dụ `RESERVATION_NOT_FOUND`).

## Queue và binding
| Queue (durable) | Routing key | Consumer |
|---|---|---|
| wms.order-created | order.created | WMS: xác nhận giữ hàng |
| crm.order-created | order.created | CRM: cộng điểm |
| tms.order-created | order.created | TMS: tạo vận đơn |
| crm.order-failed | order.failed | CRM: thu hồi điểm |
| tms.order-failed | order.failed | TMS: hủy vận đơn |
| order.order-failed | order.failed | Order Process: đánh đơn FAILED |
| `<queue>.dlq` | (qua DLX) | Chứa message lỗi sau 3 lần thử |

## Nguyên tắc độ tin cậy
- **Idempotency**: mỗi consumer ghi `eventId` vào `processed_events` trước khi xử lý;
  gặp lại thì bỏ qua. CRM/TMS thêm khóa `UNIQUE(order_id)` ở sổ điểm/vận đơn.
- **Retry + DLQ**: lỗi xử lý → thử lại tối đa 3 lần (header `x-retry`), sau đó đẩy
  vào `<queue>.dlq`. Không requeue vô hạn, không loại bỏ âm thầm.
- **Publisher confirm**: order-process chỉ trả 202 khi broker đã xác nhận nhận message;
  broker lỗi → 503, tự nhả hàng đã giữ (không báo thành công giả).
- **Correlation ID**: một mã duy nhất cho cả request, sinh ở order-process, đi theo
  header message và log của mọi service để lần vết.
- **Nhất quán cuối (eventual consistency)**: CRM/WMS/TMS có thể cập nhật lệch nhau
  trong thời gian ngắn; trạng thái đơn hiển thị `PROCESSING` cho đến khi cả 3 xong.
- **Saga compensation**: WMS phát `order.failed` khi không thấy giữ hàng; CRM thu hồi
  điểm, TMS hủy vận đơn; chống race 2 chiều bằng `reversed_orders`/`cancelled_orders`.
