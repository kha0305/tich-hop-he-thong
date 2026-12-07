# Đặc tả yêu cầu — Case Study 02: Phân tích và Thiết kế Kiến trúc Tích hợp (ABC Retail)

## 1. Constitution (Nguyên tắc bất biến)
Tham chiếu đầy đủ quy tắc dự án tại [GEMINI.md](../../GEMINI.md). Năm nguyên tắc cốt lõi áp dụng cho đặc tả và thiết kế kiến trúc tích hợp:
1. **Tách rời giữa các hệ thống (Loose Coupling & Database per Service):** Không hệ thống nào truy vấn trực tiếp vào cơ sở dữ liệu của hệ thống khác; mọi giao tiếp đi qua API Gateway, REST API có hợp đồng rõ ràng hoặc Event Broker.
2. **Truy vết và chuẩn hóa dữ liệu liên hệ thống:** Mọi thông điệp và phản hồi lỗi bắt buộc gắn `correlation_id` / `trace_id`; thời gian dùng chuẩn UTC ISO 8601 (`Z`); tiền tệ dùng số nguyên VNĐ (không dùng `float`).
3. **An toàn truyền thông và chống trùng lặp:** Mọi lời gọi giữa các service có `timeout` rõ ràng, cơ chế retry giới hạn (tối đa 3 lần) kèm Dead Letter Queue (DLQ), và thao tác ghi/đồng bộ phải đảm bảo `idempotent`.
4. **Bảo mật theo lớp:** Client bên ngoài đi qua Kong Gateway phải xác thực JWT; giao tiếp nội bộ giữa Integration Service và các hệ thống lõi dùng API Key qua biến môi trường, không hard-code bí mật.
5. **Bám sát tài liệu nguồn Markdown:** Mọi thiết kế đều căn cứ trên các tài liệu đã chuyển đổi tại `docs/md/` (đặc biệt `huong-dan-them.md`, `Case Study for System Integration.md`, `HUong dẫn Case Study 02 SE445_New.md`).

---

## 2. Bối cảnh và Mục tiêu bài toán
- **Doanh nghiệp:** Công ty bán lẻ **ABC Retail** tại Việt Nam gồm **15 chi nhánh**, **hơn 250 cửa hàng bán lẻ** và **15 website thương mại điện tử (E-commerce)**.
- **Năm hệ thống hiện hữu (Legacy Systems) hoạt động độc lập:**
  - **CRM:** Quản lý thông tin khách hàng và điểm thưởng (loyalty points).
  - **WMS:** Quản lý kho trung tâm và số lượng tồn kho theo mã sản phẩm (SKU).
  - **POS:** Hệ thống bán hàng tại hơn 250 cửa hàng vật lý (dữ liệu đầu ra cũ chưa chuẩn hóa).
  - **TMS:** Quản lý vận đơn giao hàng và đơn vị vận chuyển.
  - **E-commerce Stores:** 15 website bán hàng online theo từng chi nhánh.
- **Vấn đề thực trạng:** Kết nối dạng **Point-to-Point** chằng chịt gây mất hơn **30 ngày** để tích hợp thêm 1 kênh bán hàng mới và tốc độ xử lý đơn hàng bị nghẽn ở mức **25 đơn/giờ**.
- **Mục tiêu Case Study 02:** Phân tích nghiệp vụ 5 hệ thống, thiết kế kiến trúc tích hợp thống nhất (API-led 3 tầng + Event-Driven Architecture + Global API Gateway), xác định đầy đủ hợp đồng API (đồng bộ, bất đồng bộ, theo lô), mô hình dữ liệu chuẩn (Canonical Data Model) và Event Schema để làm bản thiết kế chuẩn cho Case Study 03 và 04.

---

## 3. Quyết định kỹ thuật đã chốt (Clarify)
Người dùng đã xác nhận 5 quyết định kỹ thuật cho chuỗi Case Study 02–04:
1. **API Gateway:** Kong Gateway Open Source (chế độ DB-less dùng file cấu hình `kong.yml`, bật plugin JWT và Rate Limiting).
2. **Ngôn ngữ Backend & Dashboard:** Python 3.11+ (FastAPI) cho Microservices/Mock Systems/AI Scripts; HTML + TailwindCSS + Chart.js cho CEO Monitoring Dashboard.
3. **Cơ sở dữ liệu:** Một container PostgreSQL 15+ chia 4 logical databases tách biệt (`order_db`, `wms_db`, `crm_db`, `tms_db`), mỗi service chỉ kết nối đúng database của mình (không JOIN chéo DB).
4. **Nhà cung cấp AI/LLM:** Gemini API (Free Tier) kèm cơ chế fallback nội bộ khi chưa có API key.
5. **Sản phẩm bàn giao Case Study 02:** Bộ tài liệu Markdown hoàn chỉnh trong `specs/` và `docs/`, kèm sơ đồ Mermaid và file đặc tả OpenAPI 3.0 YAML.

---

## 4. Tác nhân và User Stories

### 4.1. Các tác nhân (Actors)
- **Kênh bán hàng (POS / 15 Website E-commerce / Mobile App):** Gửi yêu cầu tra cứu tồn kho, tạo đơn hàng, nhận đồng bộ danh mục sản phẩm.
- **Hệ thống lõi (WMS, CRM, TMS):** Lưu trữ và xử lý nghiệp vụ chuyên biệt theo từng miền (tồn kho, điểm thưởng, vận đơn).
- **Quản trị viên / Nhân viên vận hành / CEO:** Theo dõi sức khỏe toàn hệ thống, xem hàng đợi lỗi DLQ, kích hoạt kịch bản kiểm thử và kiểm tra chuyển đổi dữ liệu POS bằng AI.

### 4.2. User Stories trọng tâm
- **US-01 (Tra cứu tồn kho đồng bộ):** Là kênh bán hàng E-commerce/POS, tôi muốn tra cứu tồn kho theo mã SKU theo thời gian thực qua API Gateway để hiển thị đúng số lượng còn hàng cho khách trước khi đặt mua.
- **US-02 (Đặt hàng bất đồng bộ):** Là khách hàng/kênh bán hàng, tôi muốn gửi yêu cầu đặt hàng và nhận phản hồi tiếp nhận ngay (`202 Accepted`) thay vì chờ từng hệ thống kho, điểm thưởng và giao hàng xử lý tuần tự.
- **US-03 (Chống quá tải & bảo mật cổng vào):** Là kiến trúc sư hệ thống, tôi muốn mọi request từ bên ngoài phải có JWT hợp lệ và bị giới hạn tần suất (Rate Limiting) tại Kong Gateway để bảo vệ các service bên trong.
- **US-04 (Xử lý lỗi và Dead Letter Queue):** Là nhân viên vận hành, tôi muốn khi một hệ thống đích như TMS tạm ngưng hoạt động, thông điệp đơn hàng được thử lại tự động tối đa 3 lần rồi đưa vào Dead Letter Queue (DLQ) để không mất dữ liệu đơn hàng.
- **US-05 (Đồng bộ danh mục theo lô):** Là bộ phận vận hành danh mục, tôi muốn hệ thống tự động đồng bộ danh mục sản phẩm từ nguồn gốc sang 15 website E-commerce vào lúc 00:00 mỗi ngày theo từng lô 100 bản ghi để giảm tải giờ cao điểm.
- **US-06 (Chuẩn hóa dữ liệu POS cũ bằng AI):** Là kỹ sư tích hợp, tôi muốn chuyển đổi payload dị biệt từ POS cũ (như `MA_SP`, `SOLUONG`, `GIABAN` hoặc XML) sang Canonical Data Model JSON chuẩn của Order Service.
- **US-07 (Giám sát tập trung cho CEO):** Là CEO/giảng viên đánh giá, tôi muốn xem trạng thái container, số lượng message RabbitMQ/DLQ và bấm kích hoạt các kịch bản kiểm thử trên Dashboard mà không truy vấn trực tiếp vào database các hệ thống lõi.

---

## 5. Yêu cầu chức năng (Functional Requirements)
- **FR-01 (Phân tích nghiệp vụ 5 hệ thống):** Tài liệu hóa phạm vi dữ liệu, nghiệp vụ cốt lõi, điểm nghẽn Point-to-Point và ma trận tương tác của CRM, WMS, POS, TMS, E-commerce.
- **FR-02 (Kiến trúc API-led Connectivity 3 tầng):** Phân tách rõ Experience APIs (phục vụ kênh bán hàng), Process APIs (điều phối nghiệp vụ Order & Inventory) và System APIs (bọc WMS, CRM, TMS).
- **FR-03 (Luồng đồng bộ - Synchronous):** Thiết kế luồng `Client -> Kong Gateway -> Experience/Process API -> WMS System API` cho tra cứu tồn kho `GET /api/v1/products/{sku}/stock` và kiểm tra tồn kho trước khi nhận đơn.
- **FR-04 (Luồng bất đồng bộ - Asynchronous & EDA):** Thiết kế luồng đặt hàng `POST /api/v1/orders` kiểm tra nhanh tồn kho rồi phát sự kiện `order.created` vào RabbitMQ Topic Exchange (`abc.orders`) và trả `202 Accepted`, để các consumer WMS, CRM, TMS xử lý song song.
- **FR-05 (Cơ chế Retry và DLQ):** Quy định rõ chiến lược thử lại 3 lần cho consumer (đặc biệt luồng tạo vận đơn TMS) trước khi định tuyến message sang Dead Letter Exchange / Dead Letter Queue (`dlq.orders`).
- **FR-06 (Luồng đồng bộ theo lô - Batch):** Thiết kế tiến trình chạy định kỳ lúc `00:00` đọc danh mục sản phẩm (`products.csv` / `products.json`), chia thành từng batch `100` bản ghi đẩy qua REST API tới các kênh E-commerce với khóa `idempotency_key`.
- **FR-07 (Bảo mật hai tầng):** Kong Gateway xác thực `Authorization: Bearer <jwt>` cho luồng client ngoài; Integration Layer gửi `X-API-Key` tới các System/Mock APIs nội bộ.
- **FR-08 (Mô hình dữ liệu & Canonical Data Model):** Định nghĩa bảng dữ liệu cho 4 database (`order_db`, `wms_db`, `crm_db`, `tms_db`), Canonical Model cho Order/Product/Customer/Shipment, và quy tắc mapping dữ liệu POS cũ.
- **FR-09 (Định nghĩa Event Schema):** Chuẩn hóa schema JSON cho các sự kiện `order.created`, `inventory.reserved`, `inventory.failed`, `points.added`, `shipment.created`, và cấu trúc bản tin DLQ.
- **FR-10 (Hợp đồng API OpenAPI 3.0):** Xuất đặc tả OpenAPI 3.0 YAML và tài liệu hợp đồng API kèm cấu trúc phản hồi lỗi chuẩn (`error_code`, `message`, `timestamp`, `trace_id`).

---

## 6. Yêu cầu phi chức năng (Non-Functional Requirements)
- **NFR-01 (Hiệu năng):** Truy vấn tồn kho đồng bộ hoàn tất `< 200ms` trong môi trường local; API đặt hàng bất đồng bộ trả `202 Accepted` trong `< 50ms` (không chờ WMS/CRM/TMS xử lý xong).
- **NFR-02 (Chống quá tải):** Kong Gateway áp dụng Rate Limiting (mặc định ngưỡng kiểm thử chặn khi vượt ngưỡng 20 req/s hoặc theo cấu hình 100 req/phút/IP tùy policy từng route) và trả HTTP `429 Too Many Requests`.
- **NFR-03 (Độ tin cậy & Idempotency):** Không mất đơn hàng khi một consumer (như `mock-tms`) ngừng hoạt động; các consumer xử lý lại hoặc nhận trùng message không tạo trùng vận đơn hay trừ tồn kho hai lần nhờ `idempotency_key` / `order_id`.
- **NFR-04 (Chi phí hạ tầng):** Toàn bộ thành phần thiết kế sử dụng công nghệ mã nguồn mở, Free Tier và chạy được qua Docker Compose trên máy cá nhân với chi phí `0 VNĐ`.
- **NFR-05 (Khả năng truy vết):** Mọi HTTP request và RabbitMQ message mang theo `correlation_id` / `trace_id`; toàn bộ timestamp chuẩn hóa UTC ISO 8601 (`Z`).
- **NFR-06 (Tính toàn vẹn tiền tệ & chữ tiếng Việt):** Số tiền, điểm thưởng quy đổi dùng kiểu số nguyên VNĐ (`INTEGER` / `BIGINT`), không dùng `float`; mã hóa toàn bộ tài liệu và dữ liệu ở chuẩn `UTF-8`.
- **NFR-07 (Độ phủ kiểm thử thiết kế):** Thiết kế API và sự kiện phải đáp ứng trọn vẹn 5 kịch bản chấm điểm (`Scenario 1` đến `Scenario 5`, mỗi kịch bản 2.0/10.0 điểm).

---

## 7. Tiêu chí nghiệm thu (Acceptance Criteria)
1. **AC-01:** Hoàn thành tài liệu phân tích nghiệp vụ bao phủ đủ 5 hệ thống (`CRM`, `WMS`, `POS`, `TMS`, `E-commerce`), làm rõ vấn đề Point-to-Point và ranh giới dữ liệu.
2. **AC-02:** Hoàn thành tài liệu thiết kế kiến trúc tích hợp có sơ đồ Mermaid thể hiện rõ kiến trúc tổng thể 3 tầng + Kong Gateway + RabbitMQ + PostgreSQL + CEO Dashboard, cùng sơ đồ luồng Đồng bộ, Bất đồng bộ (Retry 3 lần + DLQ) và Batch (00:00, batch 100).
3. **AC-03:** Hoàn thành tài liệu mô hình dữ liệu gồm Canonical Data Model, lược đồ 4 database tách biệt trên PostgreSQL (kèm ERD Mermaid) và Event Schema JSON đầy đủ trường truy vết.
4. **AC-04:** Hoàn thành file `docs/api/openapi.yaml` (chuẩn OpenAPI 3.0) và `docs/api/api-contracts.md` bao phủ toàn bộ endpoint Experience/Process/System APIs, bảo mật JWT/API Key, cấu trúc lỗi chuẩn và ánh xạ đủ 5 kịch bản kiểm thử từ tài liệu môn học.
5. **AC-05:** Không có mâu thuẫn giữa đặc tả, sơ đồ kiến trúc, mô hình dữ liệu và OpenAPI YAML; mọi file viết tiếng Việt có dấu đầy đủ, không emoji, lưu UTF-8.

---

## 8. Ngoài phạm vi Case Study 02 (Out of Scope)
- Chưa viết mã nguồn dịch vụ FastAPI, Mock Services, script AI Python và giao diện HTML/TailwindCSS Dashboard (thuộc **Case Study 03** và **Case Study 04**).
- Chưa dựng file `docker-compose.yml` hoàn chỉnh các container chạy thật và Postman Collection chi tiết từng endpoint (thuộc **Case Study 03** và **Case Study 04**).
- Không triển khai lên Cloud trả phí hoặc Kubernetes.
