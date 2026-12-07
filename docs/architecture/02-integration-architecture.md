# Thiết kế kiến trúc tích hợp — ABC Retail (Case Study 02)

## 1. Kiến trúc tổng thể (Target Architecture)
Để xóa bỏ kết nối Point-to-Point (mất > 30 ngày thêm kênh, nghẽn 25 đơn/giờ), hệ thống mới kết hợp đồng thời 3 mẫu kiến trúc:
1. **Global API Gateway (Kong Gateway — DB-less):** Điểm truy cập duy nhất tại cổng `8000` cho mọi kênh bán hàng; chịu trách nhiệm định tuyến, xác thực JWT (`Authorization: Bearer <token>`), Rate Limiting và gắn `X-Correlation-ID`.
2. **API-led Connectivity (3 tầng bằng Python FastAPI):**
   - **Experience APIs:** Chuẩn hóa giao diện API hướng ra ngoài cho Web E-commerce, POS, Mobile App (`/api/v1/orders`, `/api/v1/products/{sku}/stock`, `/api/v1/auth/token`).
   - **Process APIs:** Điều phối logic nghiệp vụ liên hệ thống (`Order Process`, `Inventory Process`, `Catalog Batch Sync`) và quản lý trạng thái đơn hàng.
   - **System APIs:** Bọc 3 hệ thống lõi (`WMS System API`, `CRM System API`, `TMS System API`), bảo vệ bằng `X-API-Key`, mỗi service chỉ truy cập duy nhất database logic của mình.
3. **Event-Driven Architecture (RabbitMQ):** Tách rời bước tiếp nhận đơn hàng khỏi chuỗi xử lý hậu cần dài (trừ kho, tích điểm, tạo vận đơn), hỗ trợ Retry tối đa 3 lần và Dead Letter Queue (DLQ).

### 1.1. Sơ đồ kiến trúc tổng thể
```mermaid
flowchart TB
    subgraph Channels["Kênh bán hàng và Người dùng"]
        WEB["15 Website E-commerce"]
        POS["250+ POS Cửa hàng"]
        CEO["CEO / Giảng viên"]
    end

    subgraph Edge["Cửa ngõ và Giám sát"]
        KONG["Kong API Gateway - DB-less (:8000) / JWT + Rate Limit"]
        DASH["CEO Monitoring Dashboard (:3000) / FastAPI + HTML/Tailwind/Chart.js"]
        AI["AI Service (Python + Gemini API / Fallback)"]
    end

    subgraph Integration["Tầng Integration Services (FastAPI :4000)"]
        EXP["Experience API Layer"]
        PROC["Process API Layer (Order / Inventory / Batch)"]
    end

    subgraph Broker["Event Broker - RabbitMQ (:5672 / :15672)"]
        EX["Topic Exchange: abc.orders"]
        QWMS["Queue: q.wms.inventory-update"]
        QCRM["Queue: q.crm.points-add"]
        QTMS["Queue: q.tms.shipment-create"]
        DLQ["Dead Letter Exchange + q.dlq.orders"]
    end

    subgraph Systems["Tầng System APIs / Mock Legacy Systems"]
        WMS["Mock WMS System API"]
        CRM["Mock CRM System API"]
        TMS["Mock TMS System API"]
    end

    subgraph Data["PostgreSQL Container (:5432) - 4 Logical DBs"]
        DB_ORD["order_db"]
        DB_WMS["wms_db"]
        DB_CRM["crm_db"]
        DB_TMS["tms_db"]
    end

    WEB -->|HTTPS + JWT| KONG
    POS -->|HTTPS + JWT| KONG
    CEO -->|Web UI| DASH

    KONG -->|Route| EXP
    EXP --> PROC

    PROC -->|Sync Stock Check + X-API-Key| WMS
    PROC -->|Save Order| DB_ORD
    PROC -->|Publish order.created| EX

    EX -->|routing: order.created| QWMS
    EX -->|routing: order.created| QCRM
    EX -->|routing: order.created| QTMS
    QTMS -->|Retry 3x Fail| DLQ

    QWMS -->|Consume| WMS
    QCRM -->|Consume| CRM
    QTMS -->|Consume| TMS

    WMS --> DB_WMS
    CRM --> DB_CRM
    TMS --> DB_TMS

    DASH -->|Trigger Test| KONG
    DASH -->|Read Metrics| Broker
    DASH -->|AI Mapping / AIOps| AI
```

---

## 2. Luồng tích hợp đồng bộ (Synchronous Integration)
Áp dụng cho nghiệp vụ cần kết quả tức thì: **Xác thực người dùng** và **Tra cứu tồn kho thời gian thực** (`GET /api/v1/products/{sku}/stock`).

- **Cơ chế hoạt động:** Client gửi request qua Kong Gateway -> kiểm tra JWT và Rate Limit -> Experience/Process API -> gọi WMS System API kèm `X-API-Key` và `timeout = 1.5s` -> trả về JSON tồn kho trong `< 200ms`.
- **Chính sách Rate Limiting:** Kong Gateway cấu hình plugin `rate-limiting` (chế độ `local`, chính sách mặc định giới hạn theo giây/phút phù hợp ngưỡng kiểm thử `20 req/s` và chuẩn tài liệu `100 req/phút` trên từng route nhạy cảm), khi vượt ngưỡng trả ngay HTTP `429 Too Many Requests` kèm header `X-RateLimit-Remaining` và `Retry-After`.

### 2.1. Sơ đồ tuần tự luồng tra cứu tồn kho đồng bộ
```mermaid
sequenceDiagram
    participant C as Client (E-commerce/POS)
    participant G as Kong Gateway
    participant I as Integration Service
    participant W as Mock WMS System API
    participant DB as PostgreSQL (wms_db)

    C->>G: GET /api/v1/products/SKU-ITEM-A/stock (Bearer JWT)
    G->>G: Xác thực JWT & Kiểm tra Rate Limit
    alt Vượt quá giới hạn Rate Limit
        G-->>C: 429 Too Many Requests (RATE_LIMIT_EXCEEDED)
    else JWT không hợp lệ hoặc thiếu
        G-->>C: 401 Unauthorized (AUTH_INVALID_TOKEN)
    else Hợp lệ
        G->>I: Chuyển tiếp kèm X-Correlation-ID
        I->>W: GET /api/v1/wms/inventory/SKU-ITEM-A (X-API-Key, timeout 1.5s)
        W->>DB: SELECT available_qty FROM inventory WHERE sku = ?
        DB-->>W: Kết quả tồn kho
        W-->>I: 200 OK (JSON tồn kho)
        I-->>G: 200 OK (Canonical Stock DTO)
        G-->>C: 200 OK (< 200ms)
    end
```

---

## 3. Luồng tích hợp bất đồng bộ và Dead Letter Queue (Asynchronous + DLQ)
Áp dụng cho **Luồng xử lý đơn hàng (`POST /api/v1/orders`)** nhằm giải quyết triệt để nút thắt 25 đơn/giờ của hệ thống cũ.

### 3.1. Nguyên lý hoạt động
1. **Tiếp nhận nhanh (`< 50ms`):** Client gửi yêu cầu đặt hàng qua Kong Gateway -> Order Process Service kiểm tra tính hợp lệ dữ liệu và gọi nhanh WMS kiểm tra còn đủ tồn kho -> lưu trạng thái đơn `ACCEPTED` vào `order_db` -> publish sự kiện `order.created` lên Exchange `abc.orders` (RabbitMQ với `delivery_mode=2` bền vững) -> trả về **`202 Accepted`** ngay lập tức cho Client.
2. **Xử lý song song (Fan-out via Topic Exchange):** Exchange `abc.orders` định tuyến sự kiện có routing key `order.created` tới 3 queue độc lập:
   - `q.wms.inventory-update`: Trừ tồn kho trong `wms_db`.
   - `q.crm.points-add`: Cộng điểm thưởng cho khách hàng trong `crm_db`.
   - `q.tms.shipment-create`: Tạo vận đơn `PENDING_PICKUP` trong `tms_db`.
3. **Chống mất dữ liệu với Retry 3 lần và DLQ:**
   - Khi một consumer (ví dụ Consumer gọi `mock-tms`) gặp lỗi kết nối hoặc timeout (`3s`), consumer không `ack` ngay mà đẩy lại qua retry queue với TTL trễ tăng dần (`1s -> 2s -> 4s`, bộ đếm `x-retry-count` tối đa **3 lần**).
   - Sau 3 lần thử thất bại, message được route qua Dead Letter Exchange `dlx.orders` vào hàng đợi **`q.dlq.orders`** để lưu giữ an toàn, đồng thời phát cảnh báo lên CEO Dashboard.
4. **Đảm bảo Idempotency:** Mỗi consumer ghi nhận `event_id` / `idempotency_key` vào bảng `processed_events` trong database riêng của mình trước khi cộng điểm, trừ kho hoặc tạo vận đơn, tránh xử lý trùng khi RabbitMQ gửi lại tin nhắn.

### 3.2. Sơ đồ tuần tự luồng đặt hàng bất đồng bộ và DLQ
```mermaid
sequenceDiagram
    participant C as Client
    participant G as Kong Gateway
    participant O as Order Process Service
    participant R as RabbitMQ (abc.orders)
    participant WMS as Consumer WMS
    participant CRM as Consumer CRM
    participant TMS as Consumer TMS
    participant DLQ as Dead Letter Queue (q.dlq.orders)

    C->>G: POST /api/v1/orders (Bearer JWT, Idempotency-Key)
    G->>O: Forward request + X-Correlation-ID
    O->>WMS: Kiểm tra nhanh đủ hàng (Sync)
    WMS-->>O: Đủ tồn kho
    O->>O: Lưu đơn (status = ACCEPTED) vào order_db
    O->>R: Publish event order.created
    O-->>G: 202 Accepted (order_id, status ACCEPTED)
    G-->>C: 202 Accepted (< 50ms)

    par Xử lý song song qua 3 Queue
        R->>WMS: Deliver từ q.wms.inventory-update
        WMS-->>R: ACK (Đã trừ tồn kho)
    and
        R->>CRM: Deliver từ q.crm.points-add
        CRM-->>R: ACK (Đã cộng điểm thưởng)
    and
        R->>TMS: Deliver từ q.tms.shipment-create
        alt Mock TMS đang chạy
            TMS-->>R: ACK (Tạo vận đơn PENDING_PICKUP)
        else Mock TMS bị ngắt (Scenario 3)
            TMS--xR: Lỗi kết nối / Timeout
            Note over R,TMS: Retry lần 1 -> lần 2 -> lần 3
            R->>DLQ: Đẩy message sang dlx.orders -> q.dlq.orders
        end
    end
```

---

## 4. Luồng đồng bộ theo lô (Batch Integration)
Áp dụng cho **Đồng bộ danh mục sản phẩm cuối ngày** từ kho dữ liệu gốc (PIM / Legacy Catalog `products.csv` hoặc `products.json`) sang **15 website E-commerce chi nhánh**.

- **Lịch chạy:** `00:00` hằng ngày (hỗ trợ kích hoạt thủ công qua API/CLI khi kiểm thử).
- **Cơ chế xử lý:**
  1. Đọc file dữ liệu nguồn theo từng dòng (streaming, không nạp toàn bộ file lớn vào RAM).
  2. Chuẩn hóa và kiểm tra hợp lệ từng bản ghi (SKU, tên sản phẩm UTF-8, đơn giá nguyên VNĐ, trạng thái).
  3. Chia thành các lô cố định **`batch_size = 100` bản ghi/lô**.
  4. Gửi tuần tự từng lô qua REST API (`POST /api/v1/catalog/sync-batch`) với `idempotency_key` theo `(batch_date, batch_index)` và cơ chế retry tối đa 3 lần nếu một chi nhánh phản hồi lỗi tạm thời.
  5. Ghi log tổng kết (`total_records`, `success_batches`, `failed_records`, `correlation_id`).

```mermaid
flowchart LR
    CRON["Lịch chạy 00:00"] --> READ["Đọc stream products.csv / json"]
    READ --> VALID["Kiểm tra hợp lệ & chuẩn hóa UTF-8"]
    VALID --> CHUNK["Chia từng lô 100 bản ghi"]
    CHUNK --> PUSH["Gửi REST API sang 15 E-commerce (Retry <= 3x)"]
    PUSH --> LOG["Ghi báo cáo Batch + trace_id"]
```

---

## 5. Bảo mật, Truy vết và Giám sát (Security, Observability & AI)

### 5.1. Bảo mật theo tầng
- **Cổng ngoài (Client -> Kong Gateway):** Xác thực JWT (`HS256` hoặc `RS256` qua `JWT_SECRET` trong biến môi trường). Token mang `sub`, `role`, `channel_id`, `exp`. Kong từ chối mọi request thiếu hoặc sai chữ ký trước khi vào bên trong.
- **Nội bộ (Integration Services -> System/Mock APIs):** Bắt buộc truyền header `X-API-Key` khớp biến môi trường `INTERNAL_API_KEY`.
- **Tầng dữ liệu (PostgreSQL):** Tạo 4 user riêng biệt (`order_user`, `wms_user`, `crm_user`, `tms_user`), mỗi user chỉ có quyền trên đúng 1 logical database tương ứng.

### 5.2. Truy vết xuyên suốt (Distributed Tracing)
- Kong Gateway kiểm tra header `X-Correlation-ID`; nếu chưa có sẽ tự sinh UUID v4.
- Header này được truyền tiếp trong mọi lời gọi HTTP nội bộ, gắn vào `properties.correlation_id` của RabbitMQ message, in trong toàn bộ structured log JSON và trả về trong trường `trace_id` của phản hồi lỗi chuẩn.

### 5.3. Kiến trúc AI Data Mapping & AIOps
- **AI Data Mapping (Scenario 4):** Dịch vụ/Script Python nhận payload cũ từ POS (`XML` hoặc `JSON` dạng `MA_SP`, `SOLUONG`, `GIABAN`), dựng prompt chuẩn hóa sang Canonical Order Model và gọi **Gemini API**. Nếu chưa cấu hình `GEMINI_API_KEY` hoặc API timeout (`5s`), hệ thống tự động kích hoạt bộ quy tắc chuyển đổi nội bộ (deterministic fallback) và đánh dấu trường `mapping_source: "gemini" | "fallback"` trong kết quả.
- **AIOps (tùy chọn nâng cao):** Đọc 20 dòng log lỗi gần nhất từ container hoặc tệp log, gửi sang Gemini API để tóm tắt nguyên nhân và gợi ý xử lý.

### 5.4. Kiến trúc CEO Monitoring Dashboard
- **Nguyên tắc Event/Metric-driven:** Dashboard Backend (FastAPI) **không truy vấn trực tiếp** vào `wms_db`, `crm_db`, `tms_db` hay `order_db`.
- **Nguồn thu thập dữ liệu:**
  - **Docker Engine Socket (`/var/run/docker.sock`):** Kiểm tra trạng thái sống/chết (`healthy` / `offline`) của các container mỗi 3 giây.
  - **RabbitMQ Management API (`http://rabbitmq:15672/api`):** Đọc số message đang chờ, tốc độ xử lý và số message trong `q.dlq.orders`.
  - **Event Log Stream:** Nhận log sự kiện từ các service và đẩy real-time ra giao diện HTML/TailwindCSS/Chart.js qua **Server-Sent Events (SSE)** hoặc WebSocket.
- **Interactive Scenario Testing Mode:** Cung cấp các nút bấm trên giao diện để kích hoạt trực tiếp 5 kịch bản kiểm thử (đặt hàng, spam tra tồn kho 50 req/s, dừng/bật container `mock-tms` để test DLQ, chạy AI Data Mapping).

---

## 6. Quy hoạch cổng và dịch vụ mạng nội bộ (`integration-net`)
| Service Name (Docker DNS) | Thành phần | Cổng nội bộ | Cổng map ra máy chủ | Database sử dụng |
| --- | --- | --- | --- | --- |
| `kong-gateway` | Kong Gateway (DB-less) | `8000` | `8000` | Không (đọc `kong.yml`) |
| `rabbitmq` | RabbitMQ + Management UI | `5672`, `15672` | `5672`, `15672` | Nội bộ RabbitMQ |
| `postgres` | PostgreSQL 15+ (4 logical DBs) | `5432` | `5432` | `order_db`, `wms_db`, `crm_db`, `tms_db` |
| `integration-service` | Experience + Process APIs (FastAPI) | `4000` | `4000` | `order_db` |
| `mock-wms` | WMS System API + Consumer (FastAPI) | `8001` | `8001` (tùy chọn debug) | `wms_db` |
| `mock-crm` | CRM System API + Consumer (FastAPI) | `8002` | `8002` (tùy chọn debug) | `crm_db` |
| `mock-tms` | TMS System API + Consumer (FastAPI) | `8003` | `8003` (tùy chọn debug) | `tms_db` |
| `ai-service` | AI Mapping & AIOps (FastAPI) | `8004` | `8004` | Không |
| `dashboard-service` | CEO Dashboard Backend + UI | `3000` | `3000` | Không |
