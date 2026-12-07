# Mô hình dữ liệu và Event Schema — ABC Retail (Case Study 02)

## 1. Quy ước dữ liệu chung
- **Thời gian:** Toàn bộ cột thời gian trong PostgreSQL dùng `TIMESTAMPTZ` ở múi giờ UTC; khi trao đổi qua API và RabbitMQ luôn xuất chuẩn **UTC ISO 8601 kết thúc bằng `Z`** (ví dụ: `2026-12-07T08:30:00Z`).
- **Tiền tệ:** Toàn bộ giá bán, tổng tiền dùng **số nguyên VNĐ** (`BIGINT` trong DB, `integer` trong JSON), tuyệt đối không dùng `float` để tránh sai số làm tròn.
- **Mã hóa:** Toàn bộ database, API và thông điệp dùng chuẩn **UTF-8**, bảo toàn tiếng Việt có dấu.
- **Định danh & Truy vết:** Mọi sự kiện và thao tác ghi mang theo `correlation_id` (UUID v4) và `idempotency_key` để đảm bảo xử lý lại an toàn.

---

## 2. Canonical Data Model (CDM)

### 2.1. Canonical Order & Order Item
```json
{
  "order_id": "ORD-2026-001",
  "customer_id": "CUST-8899",
  "store_id": "STORE-015",
  "channel": "ECOMMERCE",
  "items": [
    {
      "sku": "SKU-ITEM-A",
      "quantity": 2,
      "unit_price": 150000
    }
  ],
  "total_amount": 300000,
  "currency": "VND",
  "payment_status": "PAID",
  "status": "ACCEPTED",
  "created_at": "2026-12-07T08:30:00Z"
}
```

### 2.2. Canonical Product / Stock & Batch Item
```json
{
  "sku": "SKU-ITEM-A",
  "name": "Áo thun thể thao ABC",
  "unit_price": 150000,
  "available_quantity": 98,
  "reserved_quantity": 2,
  "warehouse_code": "WH-CENTRAL-01",
  "updated_at": "2026-12-07T08:30:01Z"
}
```

### 2.3. Quy tắc ánh xạ dữ liệu POS cũ sang Canonical Model (AI Data Mapping)
Dữ liệu từ các máy POS cũ thường ở dạng JSON không chuẩn hoặc XML. Tầng chuyển đổi (AI Service dùng Gemini API / fallback) ánh xạ về Canonical Model theo bảng sau:

| Trường nguồn (POS cũ JSON / XML) | Trường đích (Canonical JSON) | Kiểu dữ liệu đích | Quy tắc chuẩn hóa |
| --- | --- | --- | --- |
| `MA_SP` / `<MaSanPham>` | `sku` | `string` | Cắt khoảng trắng, viết hoa |
| `SOLUONG` / `<SoLuong>` | `quantity` | `integer` | Ép kiểu số nguyên `>= 1` |
| `GIABAN` / `<GiaBan>` | `unit_price` | `integer` | Ép kiểu số nguyên VNĐ `>= 0` |
| `MA_KH` / `<MaKhachHang>` | `customer_id` | `string` | Tùy chọn, mặc định `"WALK-IN"` nếu khách lẻ |
| `MA_CH` / `<MaCuaHang>` | `store_id` | `string` | Chuẩn hóa mã cửa hàng |

**Ví dụ chuyển đổi chuẩn:**
- Đầu vào POS cũ (JSON):
  `{"MA_SP": "SKU123", "SOLUONG": 5, "GIABAN": 150000}`
- Đầu ra Canonical Item chuẩn:
  `{"sku": "SKU123", "quantity": 5, "unitPrice": 150000}` *(hoặc `unit_price` tùy endpoint nội bộ; tài liệu OpenAPI hỗ trợ nhất quán `unitPrice` cho output của AI Data Mapping theo đúng đề bài Scenario 4 và `unit_price`/`price` rõ ràng cho Order API)*.

---

## 3. Thiết kế cơ sở dữ liệu (1 PostgreSQL Container — 4 Logical Databases)
Để tiết kiệm RAM nhưng vẫn tuân thủ mẫu **Database per Service**, một container PostgreSQL 15+ tạo 4 database độc lập với 4 tài khoản riêng (`order_user`, `wms_user`, `crm_user`, `tms_user`). Mỗi service chỉ có quyền đọc/ghi trong database của chính mình.

### 3.1. Sơ đồ ERD của 4 Logical Databases
```mermaid
erDiagram
    ORDERS {
        varchar order_id PK
        varchar customer_id
        varchar store_id
        varchar channel
        bigint total_amount
        varchar payment_status
        varchar status
        varchar idempotency_key UK
        varchar correlation_id
        timestamptz created_at
    }
    ORDER_ITEMS {
        bigserial id PK
        varchar order_id FK
        varchar sku
        int quantity
        bigint unit_price
    }
    ORDERS ||--|{ ORDER_ITEMS : contains

    INVENTORY {
        varchar sku PK
        varchar product_name
        bigint unit_price
        int available_quantity
        int reserved_quantity
        timestamptz updated_at
    }
    WMS_PROCESSED_EVENTS {
        varchar event_id PK
        varchar order_id
        timestamptz processed_at
    }
    INVENTORY ||--o{ WMS_PROCESSED_EVENTS : tracked_by

    CUSTOMERS {
        varchar customer_id PK
        varchar full_name
        varchar phone
        int points_balance
        timestamptz updated_at
    }
    POINT_TRANSACTIONS {
        bigserial id PK
        varchar customer_id FK
        varchar order_id
        int points_delta
        varchar event_id UK
        timestamptz created_at
    }
    CUSTOMERS ||--o{ POINT_TRANSACTIONS : earns

    SHIPMENTS {
        varchar shipment_id PK
        varchar order_id UK
        varchar store_id
        varchar carrier
        varchar status
        varchar event_id UK
        timestamptz created_at
    }
```

### 3.2. Phân bổ bảng theo từng Database
1. **`order_db` (Order Process Service):**
   - `orders`: Lưu thông tin đơn hàng (`order_id` PK, `idempotency_key` UNIQUE để chống tạo trùng đơn khi client retry, `status` gồm `ACCEPTED`, `PROCESSING`, `COMPLETED`, `PARTIAL_FAILED`).
   - `order_items`: Lưu chi tiết SKU, `quantity`, `unit_price` (VNĐ).
   - `batch_sync_logs`: Ghi lịch sử đồng bộ danh mục lúc `00:00` (`batch_id`, `batch_date`, `batch_index`, `record_count`, `status`).
2. **`wms_db` (Mock WMS System API & Consumer):**
   - `inventory`: Lưu `sku`, `product_name`, `unit_price`, `available_quantity`, `reserved_quantity`. Cập nhật tồn kho bằng câu lệnh nguyên tử `UPDATE inventory SET available_quantity = available_quantity - :qty WHERE sku = :sku AND available_quantity >= :qty` để tránh race condition.
   - `wms_processed_events`: Lưu `event_id` (PK) đã trừ kho thành công để đảm bảo idempotent.
3. **`crm_db` (Mock CRM System API & Consumer):**
   - `customers`: Lưu `customer_id`, `full_name`, `points_balance`. Quy ước tích điểm: `1 điểm / 10.000 VNĐ` (chia nguyên `total_amount // 10000`).
   - `point_transactions`: Lưu lịch sử cộng điểm kèm `event_id` UNIQUE để chống cộng điểm 2 lần.
4. **`tms_db` (Mock TMS System API & Consumer):**
   - `shipments`: Lưu `shipment_id`, `order_id` UNIQUE, `status` mặc định `PENDING_PICKUP`, `event_id` UNIQUE.

---

## 4. Topology RabbitMQ và Event Schema

### 4.1. Cấu hình Topology RabbitMQ
| Thành phần | Tên | Kiểu / Tham số | Mục đích |
| --- | --- | --- | --- |
| Main Exchange | `abc.orders` | `topic`, `durable=true` | Tiếp nhận các sự kiện vòng đời đơn hàng |
| Dead Letter Exchange | `dlx.orders` | `topic`, `durable=true` | Nhận các message xử lý thất bại sau 3 lần retry |
| WMS Queue | `q.wms.inventory-update` | Binding key: `order.created` | Consumer WMS nhận để giảm tồn kho |
| CRM Queue | `q.crm.points-add` | Binding key: `order.created` | Consumer CRM nhận để cộng điểm thưởng |
| TMS Queue | `q.tms.shipment-create` | Binding key: `order.created`, DLX: `dlx.orders` | Consumer TMS nhận để tạo vận đơn |
| Dead Letter Queue | `q.dlq.orders` | Binding key: `#` từ `dlx.orders` | Lưu giữ an toàn đơn hàng lỗi (đặc biệt khi TMS down) |

### 4.2. Phong bì chuẩn cho mọi Event (Event Envelope)
Mọi bản tin đẩy vào RabbitMQ bắt buộc tuân theo cấu trúc chuẩn sau:
```json
{
  "event_id": "evt-9f8e7d6c-5b4a-4321-9876-1234567890ab",
  "event_type": "order.created",
  "event_version": "1.0",
  "occurred_at": "2026-12-07T08:30:00Z",
  "correlation_id": "corr-11223344-5566-7788-99aa-bbccddeeff00",
  "idempotency_key": "idem-ORD-2026-001",
  "source": "integration-service",
  "data": {}
}
```

### 4.3. Schema chi tiết các sự kiện nghiệp vụ

#### Sự kiện 1: `order.created` (Routing key: `order.created`)
```json
{
  "event_id": "evt-9f8e7d6c-5b4a-4321-9876-1234567890ab",
  "event_type": "order.created",
  "event_version": "1.0",
  "occurred_at": "2026-12-07T08:30:00Z",
  "correlation_id": "corr-11223344-5566-7788-99aa-bbccddeeff00",
  "idempotency_key": "ORD-2026-001",
  "source": "integration-service",
  "data": {
    "order_id": "ORD-2026-001",
    "customer_id": "CUST-8899",
    "store_id": "STORE-015",
    "items": [
      {
        "sku": "SKU-ITEM-A",
        "quantity": 2,
        "unit_price": 150000
      }
    ],
    "total_amount": 300000,
    "payment_status": "PAID"
  }
}
```

#### Sự kiện 2: `inventory.updated` (WMS phát sau khi trừ kho)
```json
{
  "event_id": "evt-22222222-aaaa-4bbb-8ccc-000000000001",
  "event_type": "inventory.updated",
  "event_version": "1.0",
  "occurred_at": "2026-12-07T08:30:01Z",
  "correlation_id": "corr-11223344-5566-7788-99aa-bbccddeeff00",
  "idempotency_key": "wms-ORD-2026-001",
  "source": "mock-wms",
  "data": {
    "order_id": "ORD-2026-001",
    "sku": "SKU-ITEM-A",
    "deducted_quantity": 2,
    "remaining_quantity": 98
  }
}
```

#### Sự kiện 3: `points.added` (CRM phát sau khi cộng điểm)
```json
{
  "event_id": "evt-33333333-aaaa-4bbb-8ccc-000000000002",
  "event_type": "points.added",
  "event_version": "1.0",
  "occurred_at": "2026-12-07T08:30:01Z",
  "correlation_id": "corr-11223344-5566-7788-99aa-bbccddeeff00",
  "idempotency_key": "crm-ORD-2026-001",
  "source": "mock-crm",
  "data": {
    "order_id": "ORD-2026-001",
    "customer_id": "CUST-8899",
    "points_added": 30,
    "new_points_balance": 130
  }
}
```

#### Sự kiện 4: `shipment.created` (TMS phát sau khi tạo vận đơn)
```json
{
  "event_id": "evt-44444444-aaaa-4bbb-8ccc-000000000003",
  "event_type": "shipment.created",
  "event_version": "1.0",
  "occurred_at": "2026-12-07T08:30:02Z",
  "correlation_id": "corr-11223344-5566-7788-99aa-bbccddeeff00",
  "idempotency_key": "tms-ORD-2026-001",
  "source": "mock-tms",
  "data": {
    "shipment_id": "SHP-2026-001",
    "order_id": "ORD-2026-001",
    "status": "PENDING_PICKUP"
  }
}
```

#### Sự kiện 5: Bản tin trong Dead Letter Queue (`q.dlq.orders`)
Khi consumer thử lại 3 lần thất bại, bản tin gốc được bọc thêm thông tin lỗi (qua header `x-retry-count`, `x-last-error`, `x-failed-service`, `x-failed-at` hoặc payload bọc chuẩn để CEO Dashboard hiển thị chi tiết):
```json
{
  "event_id": "evt-9f8e7d6c-5b4a-4321-9876-1234567890ab",
  "event_type": "order.created",
  "correlation_id": "corr-11223344-5566-7788-99aa-bbccddeeff00",
  "dlq_metadata": {
    "failed_service": "mock-tms",
    "original_queue": "q.tms.shipment-create",
    "retry_count": 3,
    "last_error": "ConnectionError: Cannot reach http://mock-tms:8003/api/v1/tms/shipments",
    "failed_at": "2026-12-07T08:30:09Z"
  },
  "original_payload": {
    "order_id": "ORD-2026-001",
    "customer_id": "CUST-8899",
    "store_id": "STORE-015",
    "total_amount": 300000
  }
}
```
