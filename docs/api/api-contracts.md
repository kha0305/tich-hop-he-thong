# Tài liệu Hợp đồng API — ABC Retail (Case Study 02)

Tài liệu này mô tả chi tiết hợp đồng giao tiếp cho các API được khai báo trong [openapi.yaml](./openapi.yaml), bảo đảm thống nhất giữa các tầng Kong Gateway, Integration Services, Mock Legacy Systems và AI Service.

---

## 1. Quy chuẩn giao tiếp và Bảo mật
- **Base URL qua Kong Gateway:** `http://localhost:8000`
- **Header xác thực phía Client (bên ngoài):**
  - `Authorization: Bearer <access_token>` (JWT ký bằng `JWT_SECRET`, kiểm tra tại Kong Gateway).
- **Header xác thực nội bộ (Service-to-Service):**
  - `X-API-Key: <INTERNAL_API_KEY>` (bắt buộc cho mọi request vào `mock-wms`, `mock-crm`, `mock-tms`).
- **Header truy vết & chống trùng:**
  - `X-Correlation-ID`: UUID v4 xuyên suốt chuỗi gọi; nếu client không gửi, Kong Gateway tự sinh mới.
  - `Idempotency-Key`: Khuyến nghị gửi với `POST /api/v1/orders` và `POST /api/v1/catalog/sync-batch` để tránh ghi trùng khi thử lại.

---

## 2. Cấu trúc phản hồi lỗi chuẩn (Error Contract)
Mọi dịch vụ khi trả lỗi `4xx`/`5xx` bắt buộc trả về JSON thống nhất gồm 4 trường:
```json
{
  "error_code": "INSUFFICIENT_STOCK",
  "message": "Sản phẩm SKU-ITEM-A không đủ số lượng tồn kho.",
  "timestamp": "2026-12-07T08:30:00Z",
  "trace_id": "corr-11223344-5566-7788-99aa-bbccddeeff00"
}
```

### Danh mục mã lỗi chuẩn hóa
| HTTP Status | `error_code` | Ý nghĩa |
| --- | --- | --- |
| `400` | `VALIDATION_ERROR` | Thiếu trường bắt buộc, số lượng `< 1`, tiền không phải số nguyên |
| `401` | `AUTH_INVALID_TOKEN` | Thiếu, hết hạn hoặc sai chữ ký JWT tại Kong Gateway |
| `403` | `INTERNAL_AUTH_FAILED` | Sai hoặc thiếu `X-API-Key` ở System API nội bộ |
| `404` | `RESOURCE_NOT_FOUND` | Không tìm thấy `sku`, `order_id`, hoặc `customer_id` |
| `409` | `INSUFFICIENT_STOCK` / `DUPLICATE_IDEMPOTENCY_KEY` | Hết hàng hoặc xung đột thao tác lặp lại |
| `422` | `AI_MAPPING_UNPARSEABLE` | Payload POS đầu vào không hợp lệ, không bóc tách được |
| `429` | `RATE_LIMIT_EXCEEDED` | Vượt quá giới hạn request tại Kong Gateway |
| `503` | `UPSTREAM_UNAVAILABLE` / `BROKER_UNAVAILABLE` | Hệ thống đích hoặc RabbitMQ tạm ngừng, quá `timeout` |

---

## 3. Tổng hợp danh sách Endpoint theo tầng

### 3.1. Tầng Gateway / Experience & Process APIs
| Tầng | Method & Path | Chế độ | Timeout & SLA | Mô tả ngắn |
| --- | --- | --- | --- | --- |
| Auth | `POST /api/v1/auth/token` | Đồng bộ | `< 100ms` | Cấp JWT Token để test qua Kong Gateway |
| Experience/Process | `GET /api/v1/products/{sku}/stock` | Đồng bộ | Timeout `1.5s`, SLA `< 200ms` | Tra cứu tồn kho real-time qua WMS, bật Rate Limit |
| Experience/Process | `POST /api/v1/orders` | Bán đồng bộ (`202`) | SLA `< 50ms` sau giữ hàng | Giữ hàng nguyên tử qua WMS, lưu đơn, phát `order.created` |
| Experience/Process | `GET /api/v1/orders/stats` | Đồng bộ | `< 100ms` | Thống kê số đơn theo trạng thái và theo phút cho Dashboard |
| Experience/Process | `GET /api/v1/orders/{order_id}` | Đồng bộ | `< 100ms` | Xem và đồng bộ trạng thái xử lý đơn hàng |
| Process Batch | `POST /api/v1/catalog/sync-batch` | Batch API | Timeout `5s` / lô 100 SP | Đồng bộ từng lô 100 sản phẩm tới 15 E-commerce |
| AI Service | `POST /api/v1/ai/map-pos` | Đồng bộ | Timeout `5s` + fallback | Chuyển POS JSON/XML cũ sang Canonical JSON |

### 3.2. Tầng System APIs (Mock Legacy Systems — Nội bộ)
| Dịch vụ | Method & Path | Bảo mật | Vai trò |
| --- | --- | --- | --- |
| `mock-wms` | `GET /api/v1/wms/inventory/{sku}` | `X-API-Key` | Trả số lượng tồn kho từ `wms_db` |
| `mock-wms` | `POST /api/v1/wms/inventory/reserve` | `X-API-Key` | Giữ hàng nguyên tử (`available >= qty`) tránh bán vượt |
| `mock-wms` | `POST /api/v1/wms/inventory/release` | `X-API-Key` | Nhả hàng đã giữ khi RabbitMQ/đơn lỗi |
| `mock-wms` | `GET /api/v1/wms/reservations/{order_id}` | `X-API-Key` | Tra cứu bản ghi giữ hàng theo mã đơn |
| `mock-crm` | `GET /api/v1/crm/customers/{customer_id}` | `X-API-Key` | Tra cứu thông tin và điểm thưởng khách hàng |
| `mock-crm` | `PUT /api/v1/crm/customers/{customer_id}/points` | `X-API-Key` | Cộng điểm thưởng cho khách hàng trong `crm_db` |
| `mock-tms` | `POST /api/v1/tms/shipments` | `X-API-Key` | Tạo vận đơn `PENDING_PICKUP` trong `tms_db` |
| `mock-tms` | `GET /api/v1/tms/shipments/{order_id}` | `X-API-Key` | Tra cứu vận đơn theo `order_id` hoặc `shipment_id` |

---

## 4. Ánh xạ hợp đồng API với 5 kịch bản kiểm thử (Scenarios)

| Kịch bản | Điểm | Endpoint / Thành phần liên quan | Tiêu chí kiểm chứng thiết kế |
| --- | --- | --- | --- |
| **Scenario 1:** Đặt hàng thành công | 2.0 | `POST /api/v1/orders` -> `GET /api/v1/wms/inventory/{sku}` -> RabbitMQ `order.created` -> WMS/CRM/TMS Consumers | Trả `202 Accepted` nhanh; `wms_db` giảm tồn kho, `crm_db` cộng điểm, `tms_db` có vận đơn `PENDING_PICKUP` |
| **Scenario 2:** Tra cứu tồn kho & Rate Limiting | 2.0 | `GET /api/v1/products/{sku}/stock` qua Kong Gateway (JWT + plugin `rate-limiting`) | Phản hồi `< 200ms` với request hợp lệ; gửi dồn 20 req/s bị Kong chặn và trả `429 Too Many Requests` |
| **Scenario 3:** Xử lý lỗi & Dead Letter Queue | 2.0 | Dừng container `mock-tms` -> `POST /api/v1/orders` -> Consumer TMS retry 3 lần -> `q.dlq.orders` | Hệ thống không sập; message lỗi xuất hiện trong `q.dlq.orders` trên RabbitMQ UI và CEO Dashboard |
| **Scenario 4:** Tự động hóa Data Mapping bằng AI | 2.0 | `POST /api/v1/ai/map-pos` (hoặc script Python gọi Gemini API + fallback) | Chuyển `{"MA_SP": "SKU123", "SOLUONG": 5, "GIABAN": 150000}` thành `{"sku": "SKU123", "quantity": 5, "unitPrice": 150000}` |
| **Scenario 5:** Đóng gói & Docker Compose | 2.0 | `docker compose up -d --build` + `/health` trên toàn bộ services | Mọi container đạt trạng thái `healthy` và giao tiếp qua DNS mạng `integration-net` |
