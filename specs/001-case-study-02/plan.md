# Kế hoạch thực hiện — Case Study 02: Phân tích & Thiết kế Kiến trúc Tích hợp

## 1. Tổng quan kiến trúc mục tiêu
Hệ thống tích hợp bán lẻ đa kênh (Omnichannel Retail Integration Platform) cho ABC Retail được thiết kế theo 3 trụ cột:
- **Global API Gateway:** Kong Gateway Open Source chạy chế độ DB-less (`kong.yml`), phụ trách định tuyến, xác thực JWT ở cổng ngoài (`Authorization: Bearer <token>`) và Rate Limiting.
- **API-led Connectivity (3 tầng) bằng Python FastAPI:**
  - *Experience APIs:* Giao tiếp với các kênh bán hàng (Web E-commerce, POS, Mobile) và phục vụ dữ liệu tối ưu cho client.
  - *Process APIs:* Điều phối nghiệp vụ (`Order Process Service`, `Inventory Process Service`, `Catalog Batch Sync`).
  - *System APIs:* Bọc và giả lập 3 hệ thống lõi (`WMS System API`, `CRM System API`, `TMS System API`), bảo vệ bằng `X-API-Key`.
- **Event-Driven Architecture (EDA) & Batch:**
  - RabbitMQ (`abc.orders` Topic Exchange) nhận sự kiện `order.created`, phân phối song song tới các queue `q.wms.inventory-update`, `q.crm.points-add`, `q.tms.shipment-create`.
  - Cơ chế retry 3 lần trước khi chuyển tin nhắn lỗi sang `dlx.orders` / `q.dlq.orders`.
  - Tiến trình Batch chạy lúc `00:00` mỗi ngày, chia lô 100 sản phẩm/lần đẩy sang 15 website E-commerce.
- **Tầng dữ liệu & Giám sát:**
  - Một container PostgreSQL 15+ chứa 4 logical databases (`order_db`, `wms_db`, `crm_db`, `tms_db`), không truy vấn chéo DB.
  - CEO Monitoring Dashboard (FastAPI Backend + HTML/TailwindCSS/Chart.js) thu thập số liệu qua RabbitMQ Management API, Docker Engine Socket và đẩy sự kiện qua SSE/WebSocket; kết hợp AI Data Mapping & AIOps qua Gemini API (có fallback nội bộ).

## 2. Danh sách file tạo mới và cập nhật
| STT | Đường dẫn | Mục đích | Trạng thái |
| --- | --- | --- | --- |
| 1 | `GEMINI.md` | Cập nhật mục 4 với 5 công nghệ đã chốt | Đã xong |
| 2 | `specs/001-case-study-02/spec.md` | Đặc tả yêu cầu chức năng, phi chức năng và nghiệm thu | Đã xong |
| 3 | `specs/001-case-study-02/plan.md` | Kế hoạch kiến trúc và danh mục tài liệu bàn giao | Đang tạo |
| 4 | `specs/001-case-study-02/tasks.md` | Danh sách đầu việc kiểm chứng độc lập và đối chiếu spec | Đang tạo |
| 5 | `docs/architecture/01-business-analysis.md` | Phân tích nghiệp vụ 5 hệ thống CRM, WMS, POS, TMS, E-commerce | Chờ tạo |
| 6 | `docs/architecture/02-integration-architecture.md` | Thiết kế kiến trúc tổng thể, 3 luồng Sync/Async/Batch, Security, Dashboard | Chờ tạo |
| 7 | `docs/architecture/03-data-model-and-events.md` | Canonical Data Model, lược đồ 4 PostgreSQL DBs và Event Schema JSON | Chờ tạo |
| 8 | `docs/api/openapi.yaml` | Hợp đồng API chuẩn OpenAPI 3.0 YAML | Chờ tạo |
| 9 | `docs/api/api-contracts.md` | Mô tả chi tiết endpoint, lỗi chuẩn và ánh xạ 5 Scenarios | Chờ tạo |
| 10 | `NHAT_KY_HOAT_DONG.md` | Ghi nhận nhật ký hoàn thành Case Study 02 | Chờ cập nhật |

## 3. Rủi ro thiết kế và biện pháp kiểm soát
- **Lệch cấu trúc giữa tài liệu kiến trúc và OpenAPI/Event Schema:** Giải quyết bằng cách dùng chung một bộ tên trường (`order_id`, `customer_id`, `store_id`, `sku`, `quantity`, `unit_price`, `total_amount`, `correlation_id`, `idempotency_key`) ở cả `03-data-model-and-events.md` và `openapi.yaml`.
- **Xung đột thông số giữa hai tài liệu đề bài gốc:** Hai tài liệu đều đề cập Rate Limiting (100 req/phút hoặc chặn khi spam 20 req/s) và tên endpoint tồn kho (`/api/v1/products/{sku}/stock` ở client vs `/api/v1/wms/inventory/{sku}` ở Mock WMS). Giải pháp: Phân tách rõ endpoint lớp Experience/Gateway (`/api/v1/products/{sku}/stock`) và endpoint lớp System/WMS (`/api/v1/wms/inventory/{sku}`), đồng thời giải thích chính sách Rate Limiting đáp ứng được kiểm thử 20 req/s.
- **Lỗi cú pháp YAML hoặc Mermaid:** Kiểm tra cú pháp `openapi.yaml` bằng Python `yaml` parser (nếu có `pyyaml`) hoặc kiểm tra cấu trúc khóa và đối chiếu toàn bộ sơ đồ Mermaid không dùng ký tự HTML/dấu ngoặc gây vỡ parser.

## 4. Cách kiểm chứng từng phần
- Mỗi tài liệu tạo xong được đọc lại để kiểm tra: không có placeholder dang dở, không emoji, tiếng Việt có dấu chuẩn UTF-8, liên kết chéo đúng đường dẫn.
- Kiểm tra chéo 100% yêu cầu từ `spec.md` (`FR-01`..`FR-10`, `NFR-01`..`NFR-07`, `AC-01`..`AC-05`) sang các file tài liệu và đánh dấu kết quả trong `tasks.md`.
