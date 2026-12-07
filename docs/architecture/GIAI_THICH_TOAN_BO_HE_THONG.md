# Tài liệu Giải thích Toàn bộ Hệ thống — ABC Retail Omnichannel Integration (Case Study 02–04)

Tài liệu này giải thích toàn bộ kiến trúc, Docker, từng dịch vụ, cách LLM (Gemini API) vận hành và quy trình kiểm thử theo ngôn ngữ dễ hiểu cho người mới bắt đầu.

---

## Phần 1. Bức tranh tổng thể & Lý do thiết kế

### 1.1. Bài toán của doanh nghiệp ABC Retail

Công ty bán lẻ ABC Retail có 15 chi nhánh, hơn 250 cửa hàng POS và 15 website thương mại điện tử (E-commerce), nhưng đang vận hành 5 hệ thống rời rạc:

- **WMS (Warehouse Management System):** Quản lý kho và số lượng tồn kho.
- **CRM (Customer Relationship Management):** Quản lý thông tin khách hàng và tích điểm thưởng.
- **TMS (Transportation Management System):** Quản lý vận đơn giao hàng.
- **POS (Point of Sale):** Máy bán hàng tại các cửa hàng.
- **E-commerce:** Các website bán hàng trực tuyến.

Trước đây, các hệ thống nối chéo trực tiếp với nhau (**Point-to-Point**). Kiểu nối này khiến việc mở thêm 1 kênh bán hàng mới mất hơn 30 ngày, và xử lý đơn hàng bị nghẽn (chỉ đạt 25 đơn/giờ) vì web bán hàng phải đợi kho, tích điểm và vận chuyển xử lý xong hết mới trả lời cho khách.

### 1.2. Kiến trúc giải pháp (3 mô hình kết hợp)

1. **API Gateway (Kong Gateway):** Một cửa ngõ duy nhất đứng phía trước để kiểm tra thẻ JWT, giới hạn tốc độ gọi (Rate Limiting) và gắn mã truy vết (`X-Correlation-ID`).
2. **API-led Connectivity (3 tầng API):**
    - *Experience & Process API (`integration-service`):* Tiếp nhận yêu cầu từ khách hàng, giữ hàng nhanh, lưu đơn và điều phối quy trình.
    - *System APIs (`mock-wms`, `mock-crm`, `mock-tms`):* Bọc dữ liệu riêng của từng hệ thống cũ và bảo vệ nội bộ bằng `X-API-Key`.
3. **Event-Driven Architecture — EDA (RabbitMQ):** Tác vụ nào không cần trả lời ngay (cộng điểm CRM, tạo vận đơn TMS, chốt đơn WMS) được đẩy thành sự kiện `order.created` qua RabbitMQ để chạy song song ở nền, giúp API đặt đơn trả ngay `202 Accepted` cho khách hàng.

### 1.3. Sơ đồ Kiến trúc Tổng thể (9 Containers)

```mermaid
flowchart LR
    Client["Client / Postman / POS"] -->|"HTTP :8000 (JWT + Rate Limit)"| Kong["Kong Gateway (:8000)"]
    Kong --> Int["Integration Service (:4000)"]
    Kong --> AI["AI Service (:8004)"]
    AI -->|"REST (timeout 10s)"| Gemini["Google Gemini API / Fallback"]
    Int -->|"DB rieng"| OrderDB[("order_db")]
    Int -->|"Dong bo /reserve"| WMS["Mock WMS (:8001)"]
    Int -->|"order.created"| RMQ["RabbitMQ (:5672)"]
    RMQ --> WMS
    RMQ --> CRM["Mock CRM (:8002)"]
    RMQ --> TMS["Mock TMS (:8003)"]
    WMS --> WmsDB[("wms_db")]
    CRM --> CrmDB[("crm_db")]
    TMS --> TmsDB[("tms_db")]
    RMQ -->|"Retry 3x loi"| DLQ["q.dlq.orders"]
    Dash["CEO Dashboard (:3000)"] -->|"SSE 3s / Kich ban"| Kong
    Dash -->|"Docker Socket + RMQ :15672"| RMQ
```

---

## Phần 2. Docker từ A đến Z cho người mới

### 2.1. 6 khái niệm cốt lõi của Docker
- **`Dockerfile` (Công thức đóng gói):** Tệp chỉ dẫn cách tạo môi trường chạy một dịch vụ. Ví dụ `src/mock-wms/Dockerfile` dùng `python:3.11-slim`, cài gói từ `requirements.txt`, chép thư mục `app/` vào và chạy lệnh `uvicorn`.
- **Docker Image (Khuôn mẫu / Bản cài đặt):** Sản phẩm sau khi build xong `Dockerfile` (hoặc tải sẵn từ Docker Hub như `postgres:15-alpine`, `rabbitmq:3-management-alpine`, `kong:3.7`). Image nằm yên trên đĩa, chưa chạy.
- **Docker Container (Máy tính mini đang chạy):** Khi khởi chạy một Image, nó tạo ra 1 Container chạy độc lập như một máy Linux nhỏ gọn, có CPU/RAM/cổng mạng riêng.
- **Docker Compose (`docker-compose.yml`):** Bản điều phối tổng giúp gõ một lệnh `docker compose up -d --build` là dựng toàn bộ 9 container, nối mạng và cấu hình biến môi trường tự động.
- **Network (`integration-net`) & Port Mapping:** Mạng nội bộ giúp 9 container gọi nhau bằng tên dịch vụ (ví dụ `http://mock-wms:8001`). Cổng khai báo dạng `8000:8000` nối cổng `8000` trên Windows vào cổng `8000` của container để trình duyệt/Postman truy cập được qua `http://localhost:8000`.
- **Volume (`db_data`), `.env` và `healthcheck`:**
    - `db_data` giữ dữ liệu PostgreSQL không bị mất khi tắt/bật lại container (`docker compose down`). Chỉ khi dùng `docker compose down -v` dữ liệu mới bị xóa để khởi tạo lại từ đầu.
    - `.env` chứa mật khẩu cục bộ và `GEMINI_API_KEY` (tuyệt đối không đưa lên Git). Khi sửa `.env`, cần chạy `docker compose up -d <ten-service>` để container nạp giá trị mới.
    - `healthcheck` giúp Docker kiểm tra dịch vụ thực sự sẵn sàng (`healthy`) trước khi cho các dịch vụ phụ thuộc khởi động theo (`depends_on: condition: service_healthy`).

### 2.2. Thứ tự khởi động 9 container

1. **Lớp hạ tầng nền:** `abc-postgres` (`5432`) và `abc-rabbitmq` (`5672`, `15672`) chạy trước tiên. Ở lần khởi tạo đầu tiên, Postgres chạy [infra/postgres/init-dbs.sh](init-dbs.sh) để tạo 4 database và dữ liệu mẫu.
2. **Lớp dịch vụ lõi & AI:** Sau khi Postgres + RabbitMQ `healthy`, 4 container `abc-mock-wms` (`8001`), `abc-mock-crm` (`8002`), `abc-mock-tms` (`8003`) và `abc-ai-service` (`8004`) khởi động.
3. **Lớp điều phối:** `abc-integration-service` (`4000`) đợi `postgres`, `rabbitmq` và `mock-wms` `healthy` rồi chạy.
4. **Lớp cửa ngõ & giám sát:** `abc-kong-gateway` (`8000`) nạp mẫu `kong.yml.template` thay `__JWT_SECRET__` từ `.env` và chạy; cuối cùng `abc-dashboard-service` (`3000`) bật lên với `/var/run/docker.sock` được mount vào để quan sát trạng thái toàn hệ thống.

---

## Phần 3. Chi tiết 9 Container & Luồng chạy từng bước

### 3.1. Bảng tổng hợp 9 containers

| Tên container | Cổng Host | Vai trò chính | Dữ liệu / Giao tiếp |
|---|---|---|---|
| `abc-kong-gateway` | `8000` | Cửa ngõ API Gateway: kiểm tra JWT, Rate Limit, gắn `X-Correlation-ID` | Route tới `integration-service` và `ai-service` |
| `abc-integration-service` | `4000` | Cấp JWT, điều phối tra tồn kho, đặt đơn, thống kê `/stats` | Ghi `order_db`, gọi WMS/TMS, đẩy event lên RabbitMQ |
| `abc-postgres` | `5432` | Hệ quản trị CSDL chung chứa 4 logical DB độc lập | `order_db`, `wms_db`, `crm_db`, `tms_db` |
| `abc-rabbitmq` | `5672`, `15672` | Message Broker chuyển sự kiện bất đồng bộ + DLQ | Exchange `abc.orders`, DLX `dlx.orders`, `q.dlq.orders` |
| `abc-mock-wms` | `8001` | Quản lý tồn kho, giữ hàng (`/reserve`), nhả hàng (`/release`) | DB `wms_db`, consumer đọc `q.wms.inventory-update` |
| `abc-mock-crm` | `8002` | Quản lý khách hàng và cộng/thu hồi điểm thưởng (`10.000đ = 1 điểm`) | DB `crm_db`, consumer `q.crm.points-add` & `q.crm.order-failed` |
| `abc-mock-tms` | `8003` | Tạo và hủy vận đơn (`PENDING_PICKUP` / `CANCELLED`) | DB `tms_db`, consumer `q.tms.shipment-create` & `q.tms.order-failed` |
| `abc-ai-service` | `8004` | Chuẩn hóa dữ liệu POS JSON/XML cũ bằng Gemini hoặc fallback | REST API tới Google Gemini (`gemini-3-flash-preview`) |
| `abc-dashboard-service` | `3000` | Giao diện giám sát CEO (SSE `3s`), biểu đồ và kích hoạt 5 kịch bản | Đọc Docker Socket, RabbitMQ API, Health & Metrics |

### 3.2. Đường đi của một đơn hàng thành công (Scenario 1)
1. Client gọi `POST /api/v1/auth/token` qua cổng `8000` để lấy JWT `access_token`.
2. Client gửi `POST /api/v1/orders` (kèm `Authorization: Bearer <token>` và tùy chọn `Idempotency-Key`).
3. Kong xác thực chữ ký JWT, kiểm tra Rate Limit (`15 req/s`, `100 req/min`), gắn `X-Correlation-ID` rồi chuyển vào `integration-service`.
4. `integration-service` gọi đồng bộ `POST http://mock-wms:8001/api/v1/wms/inventory/reserve` (kèm `X-API-Key`) để giữ hàng nguyên tử. Nếu thiếu hàng -> trả `409 INSUFFICIENT_STOCK`.
5. `integration-service` lưu đơn `ACCEPTED` vào `order_db`, phát sự kiện `order.created` lên exchange `abc.orders` của RabbitMQ (bật `confirm_delivery()`), rồi trả ngay **`202 Accepted`**.
6. RabbitMQ gửi đồng thời tin nhắn vào 3 queue:
    - `mock-wms` chốt giữ hàng (`RESERVED` -> `CONFIRMED`).
    - `mock-crm` cộng điểm cho khách hàng (`total_amount // 10000`).
    - `mock-tms` tạo vận đơn `PENDING_PICKUP`.
7. Khi gọi `GET /api/v1/orders/{order_id}`, `integration-service` kiểm tra xác nhận của WMS và vận đơn ở TMS rồi cập nhật trạng thái đơn sang **`CONFIRMED`**.

### 3.3. Sơ đồ Luồng xử lý Đơn hàng & Chống lỗi (Retry -> DLQ)

```mermaid
sequenceDiagram
    participant C as Client / Postman
    participant K as Kong (:8000)
    participant I as Integration (:4000)
    participant W as Mock WMS (:8001)
    participant R as RabbitMQ (:5672)
    participant CT as CRM & TMS Consumers
    C->>K: POST /api/v1/orders (Bearer JWT)
    K->>I: Kiem tra JWT + Rate Limit -> Forward
    I->>W: POST /inventory/reserve (X-API-Key)
    alt Het hang
        W-->>I: 409 INSUFFICIENT_STOCK
        I-->>C: 409 INSUFFICIENT_STOCK
    else Du hang va giu thanh cong
        I->>R: Publish order.created (confirm_delivery)
        alt RabbitMQ bi tat
            I->>W: POST /inventory/release (Nha hang)
            I-->>C: 503 BROKER_UNAVAILABLE (Don FAILED)
        else Publish thanh cong
            I-->>C: 202 Accepted (ACCEPTED)
            R->>CT: Phan phoi dong thoi
            alt Xu ly thanh cong
                CT-->>I: Cap nhat trang thai CONFIRMED
            else Consumer loi
                CT->>R: Thu lai toi da 3 lan (x-retry) -> q.dlq.orders
            end
        end
    end
```

---

## Phần 4. Các cơ chế chống lỗi thực chiến

1. **Chống bán vượt khi nhiều đơn đến cùng lúc (Concurrency / Overselling):**
    - Thao tác giữ hàng trong `wms_db` chạy câu lệnh SQL nguyên tử: `UPDATE inventory SET available_quantity = available_quantity - qty, reserved_quantity = reserved_quantity + qty WHERE sku = %s AND available_quantity >= %s` và sắp xếp các SKU theo thứ tự chữ cái trước khi cập nhật để tránh deadlock.
    - Thử nghiệm thực tế với 10 đơn hàng đồng thời đặt mỗi đơn 5 sản phẩm trên `SKU123` (tồn ban đầu 30): kết quả ra chính xác **6 đơn `202 Accepted`** và **4 đơn `409 INSUFFICIENT_STOCK`**, tồn kho về đúng `0`, không âm.
2. **Chống xử lý trùng lặp (Idempotency):**
    - Ở đầu vào API: `orders.idempotency_key` (`UNIQUE`) giúp nếu client gửi trùng `Idempotency-Key` hoặc `order_id`, hệ thống trả lại đơn đã lưu thay vì trừ kho 2 lần.
    - Ở 3 Consumer RabbitMQ: mỗi consumer đều lưu `event_id` vào bảng riêng (`wms_processed_events`, `point_transactions` / `crm_processed_events`, `tms_processed_events`) ngay trong transaction DB. Nếu tin nhắn bị phát lại lần 2 thì bỏ qua an toàn.
3. **Chống báo thành công giả khi RabbitMQ gặp sự cố (`503 BROKER_UNAVAILABLE`):**
    - `integration-service` bật `channel.confirm_delivery()`. Nếu việc publish lên RabbitMQ thất bại, hệ thống lập tức gọi `POST /api/v1/wms/inventory/release` để nhả lại số hàng đã giữ, cập nhật đơn thành `FAILED` và trả `503`.
4. **Retry 3 lần -> Dead Letter Queue (DLQ) & Saga bù trừ:**
    - Khi consumer gặp lỗi xử lý, thay vì vứt tin nhắn hoặc lặp vô tận, consumer tăng header `x-retry` và gửi lại đúng hàng đợi của riêng mình (tối đa `MAX_RETRY = 3` lần).
    - Quá 3 lần vẫn lỗi, tin nhắn được đẩy sang Dead Letter Exchange `dlx.orders` vào hàng đợi **`q.dlq.orders`** kèm header `x-error` để CEO/vận hành xem lại.
    - Khi có sự kiện `order.failed`, CRM thu hồi điểm đã cộng và TMS hủy vận đơn (`CANCELLED`) theo mô hình Saga.

---

## Phần 5. LLM (Gemini API) hoạt động thế nào trong hệ thống?

### 5.1. LLM là gì và hệ thống gọi Gemini bằng cách nào?
**LLM (Large Language Model — Mô hình ngôn ngữ lớn)** là mô hình AI hiểu và sinh văn bản/JSON theo ngữ cảnh. Thay vì cài mô hình nặng lên laptop, dự án gọi trực tiếp **Google Gemini REST API** (`gemini-3-flash-preview`, có thể đổi qua biến `GEMINI_MODEL`) bằng khóa `GEMINI_API_KEY` đọc từ file `.env`.

### 5.2. Ba vị trí sử dụng LLM trong đồ án

1. **Chuẩn hóa dữ liệu POS cũ (`src/ai-service/app/mapper.py`):**
    - Các cửa hàng POS cũ thường xuất file JSON hoặc XML với tên cột khác nhau (ví dụ `MA_SP`, `SOLUONG`, `GIABAN: "150.000"`).
    - `ai-service` gửi prompt yêu cầu Gemini chuyển đổi sang JSON chuẩn Canonical: `{"sku", "quantity", "unitPrice", "productName?"}`.
2. **Sinh kịch bản kiểm thử tự động (`scripts/aiops/testgen.py`):**
    - Đọc đặc tả API trong `docs/api/openapi.yaml` rồi yêu cầu Gemini tạo bộ request kiểm thử Postman v2.1 (gồm cả ca thành công và ca lỗi `400/401/404/409`), lưu ra `postman/ai-generated.postman_collection.json`.
3. **Trợ lý phân tích log vận hành AIOps (`scripts/aiops/aiops.py`):**
    - Đọc `20`–`30` dòng log gần nhất từ container (qua `docker logs`) hoặc từ file log, gửi cho Gemini để giải thích nguyên nhân gốc và đề xuất cách khắc phục bằng tiếng Việt.

### 5.3. Tại sao không bao giờ tin 100% đầu ra của LLM? (Cơ chế an toàn 4 lớp)

Trong hệ thống tích hợp doanh nghiệp, LLM có thể trả lời chậm, sai định dạng hoặc ngưng model cũ (như `gemini-2.0-flash` đã trả `404` và được thay bằng `gemini-3-flash-preview`). Vì vậy dự án áp dụng 4 lớp bảo vệ:

1. **Ép khuôn Prompt:** Yêu cầu rõ LLM chỉ trả JSON thuần theo schema, sau đó code tách khối `{...}` hoặc `[...]` bằng biểu thức chính quy.
2. **Kiểm tra lại bằng code (Schema Guardrail):** Mọi kết quả từ Gemini đều phải đi qua `_validate_canonical()`: kiểm tra `sku` khác rỗng, `quantity` nguyên `>= 1`, `unitPrice` nguyên `>= 0`. Nếu sai -> chặn và trả `422 AI_MAPPING_UNPARSEABLE`.
3. **Timeout & Chế độ Fallback nội bộ:** Mọi lời gọi Gemini đều có `timeout` (`10s`). Nếu chưa điền `GEMINI_API_KEY`, mất mạng, quá giờ hoặc LLM trả sai cấu trúc, hệ thống tự chuyển ngay sang **bảng ánh xạ / quy tắc trong code (`fallback` / `rule-fallback`)** và ghi rõ nguồn xử lý trong `mapping_source` / `warnings`.
4. **Bảo mật dữ liệu:** `GEMINI_API_KEY` nằm riêng trong `.env` (đã bỏ qua bởi `.gitignore`), không đưa mật khẩu, JWT hay dữ liệu thật của khách hàng lên LLM công cộng.

---

## Phần 6. CEO Monitoring Dashboard (`3000`)

Dashboard tại `http://localhost:3000` giúp CEO và giảng viên quan sát toàn bộ hệ thống mà không cần mở terminal:

- **Cập nhật thời gian thực qua SSE (`/api/events`):** Mỗi `3` giây, backend (`dashboard-service`) thu thập ảnh chụp trạng thái (`collect_snapshot`) rồi đẩy về trình duyệt qua `EventSource` (không cần bấm F5).
- **Quan sát 4 nhóm thông số:**
    1. **KPI nhanh:** Tổng đơn hàng (`CONFIRMED`, `ACCEPTED`, `FAILED`), tồn kho `SKU-ITEM-A` & `SKU123`, điểm `CUST-8899`, số lượng tin nhắn lỗi trong `q.dlq.orders`.
    2. **Sức khỏe Services & Containers:** Ping `/health` 6 dịch vụ lấy độ trễ (`ms`) và gọi Docker Engine Socket (`/var/run/docker.sock`) để biết container nào đang `UP` / `STOPPED`.
    3. **Hàng đợi RabbitMQ & Xem DLQ:** Gọi RabbitMQ Management API `/api/queues` hiển thị `Ready`, `Unacked`, `Total`. Khi `q.dlq.orders > 0`, thẻ DLQ đổi màu đỏ cảnh báo; nút **Xem DLQ** dùng `ackmode: ack_requeue_true` để đọc nội dung lỗi mà **không xóa mất tin nhắn** trên hàng đợi.
    4. **Biểu đồ & 5 nút kích hoạt kịch bản:** Vẽ biểu đồ đơn/phút (`Chart.js`) và tỷ lệ `200 OK` vs `429 Rate Limited`, kèm các nút bấm chạy trực tiếp Scenario 1 (tạo đơn), Scenario 2 (spam 50 request), Scenario 3A (dừng/bật `abc-mock-tms`), Scenario 3B (gây lỗi TMS retry 3 lần -> DLQ) và Scenario 4 (chuyển đổi POS XML/JSON bằng AI).

---

## Phần 7. Cơ sở dữ liệu (4 logical DBs) & Cấu trúc thư mục

### 7.1. Sơ đồ 4 Database độc lập trong PostgreSQL

- **`order_db` (của `integration-service`):**
    - `orders` (`order_id`, `customer_id`, `store_id`, `channel`, `total_amount` kiểu `BIGINT` VNĐ, `payment_status`, `status`, `idempotency_key` `UNIQUE`, `correlation_id`, `created_at` UTC).
    - `order_items` (chi tiết từng SKU của đơn), `batch_sync_logs`, `order_processed_events`.
- **`wms_db` (của `mock-wms`):**
    - `inventory` (`sku`, `product_name`, `unit_price`, `available_quantity >= 0`, `reserved_quantity >= 0`).
    - `wms_reservations` (lưu giữ hàng theo `(order_id, sku)` với trạng thái `RESERVED` / `CONFIRMED` / `RELEASED`).
    - `wms_processed_events` (`event_id` `PRIMARY KEY` chống trừ trùng).
- **`crm_db` (của `mock-crm`):**
    - `customers` (`customer_id`, `full_name`, `phone`, `points_balance >= 0`).
    - `point_transactions` (`event_id` `UNIQUE`, `points_delta`), `crm_processed_events`.
- **`tms_db` (của `mock-tms`):**
    - `shipments` (`shipment_id`, `order_id` `UNIQUE`, `carrier`, `status`), `tms_processed_events`.

### 7.2. Cấu trúc thư mục mã nguồn

- `src/`: Mã nguồn và `Dockerfile` của 6 microservices (`integration-service`, `mock-wms`, `mock-crm`, `mock-tms`, `ai-service`, `dashboard-service`).
- `infra/`: Cấu hình Postgres (`init-dbs.sh`) và Kong Gateway (`kong.yml.template`).
- `scripts/`: Công cụ chuyển tài liệu (`convert_docs.py`), reset dữ liệu mẫu (`reset-db.ps1`) và AIOps (`aiops/testgen.py`, `aiops/aiops.py`).
- `postman/`: Collection chuẩn (`integration-project.postman_collection.json`), môi trường (`local`, `docker`) và collection do AI sinh (`ai-generated.postman_collection.json`).
- `tests/`: Bộ kiểm thử đơn vị và E2E Docker (`18/18` test PASS).
- `docs/`: Kiến trúc (`architecture/`), hợp đồng API (`api/openapi.yaml`, `api/api-contracts.md`), báo cáo kiểm thử (`test-report/TEST-REPORT.md`), tài liệu gốc (`nguon/` -> `md/`).
- `specs/`: Hồ sơ đặc tả, kế hoạch và danh sách việc cho từng Case Study.

---

## Phần 8. Sổ tay vận hành, Test & Câu hỏi bảo vệ đồ án

### 8.1. Các lệnh vận hành thường dùng

- **Khởi tạo `.env` tự động trên máy mới (bấm đúp file `.bat` hoặc chạy lệnh):** `.\scripts\init-env.bat` (hoặc `.\scripts\init-env.ps1`)
- **Khởi động hệ thống:** `docker compose up -d --build`
- **Kiểm tra trạng thái 9 container:** `docker compose ps`
- **Reset nhanh dữ liệu mẫu về ban đầu:** `.\scripts\reset-db.ps1`
- **Chạy toàn bộ 18 bài test (cả unit và E2E trên Docker thật):**

```powershell
$env:RUN_E2E="1"; python -m unittest discover -s tests -v
```

- **Chạy trợ lý AIOps đọc log container:**

```powershell
python scripts/aiops/aiops.py --container abc-mock-tms --lines 30
```

### 8.2. Câu hỏi giảng viên thường hỏi khi bảo vệ (gợi ý trả lời)

1. **Vì sao không trừ kho bất đồng bộ hoàn toàn mà phải gọi `/reserve` đồng bộ trước khi trả `202`?**
    - *Trả lời:* Nếu chỉ kiểm tra rồi đẩy queue mới trừ kho, 25 đơn đến cùng lúc khi kho còn 20 đều thấy còn hàng và trả `202`, dẫn tới bán vượt (overselling). Giữ hàng nguyên tử qua `/reserve` trước khi trả `202` đảm bảo luôn chỉ có tối đa 20 đơn thành công và 5 đơn bị từ chối `409`.
2. **Nếu RabbitMQ đang bị tắt khi khách đặt đơn thì sao?**
    - *Trả lời:* `integration-service` bật `confirm_delivery()`. Khi publish thất bại, nó tự gọi `/release` nhả lại hàng đã giữ trong WMS, đánh đơn thành `FAILED` và trả `503 BROKER_UNAVAILABLE`, tuyệt đối không báo `202` giả.
3. **Điều gì xảy ra nếu `mock-tms` bị dừng hoặc lỗi liên tiếp?**
    - *Trả lời:* Nếu container `mock-tms` dừng, tin nhắn nằm chờ an toàn trong queue `q.tms.shipment-create` và tự xử lý bù khi container bật lại. Nếu consumer xử lý gặp lỗi, cơ chế retry thử lại tối đa 3 lần qua `x-retry` rồi đẩy vào `q.dlq.orders` để quan sát trên CEO Dashboard.
4. **Nếu Gemini API hết hạn mức hoặc mất mạng thì hệ thống có chết không?**
    - *Trả lời:* Không. Cả `ai-service` và 2 script `aiops` đều tự động chuyển sang cơ chế `fallback` theo quy tắc nội bộ, đồng thời vẫn chạy kiểm tra schema đầu ra để bảo đảm dữ liệu sạch.
