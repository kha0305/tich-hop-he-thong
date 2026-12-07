<!-- Nguồn trong zip: services/dashboard/README.md -->

# Dashboard giám sát tập trung (Case Study 04)

Giao diện web cho CEO và giảng viên theo dõi hệ thống tích hợp mà không cần
mở terminal hay soi log từng container. Mở tại http://localhost:3000 sau khi
chạy Docker Compose.

## Chức năng

- **Sức khỏe hệ thống (Kịch bản 5):** trạng thái các container cs02-*
  (đọc qua Docker Socket API), kiểm tra API trực tiếp tới từng service,
  kiểm tra Gateway qua Nginx. Tự động cập nhật mỗi 3 giây qua SSE.
- **Số liệu nhanh:** số đơn theo trạng thái PROCESSING/CONFIRMED/FAILED,
  tồn kho SKU-001/SKU-002, điểm CUS-001, biểu đồ đơn hàng mỗi phút
  (15 phút gần nhất, đọc từ endpoint `/stats` của Order Process API).
- **Hàng đợi RabbitMQ:** số message Ready/Unacked/Total từng queue, đọc qua
  RabbitMQ Management API. Hàng đợi DLQ đổi màu đỏ khi có message, bấm
  "Xem nội dung" để đọc thử message mà không xóa khỏi hàng đợi.
- **Kích hoạt kịch bản:**
  - Kịch bản 1: tạo đơn hàng qua Gateway, chờ trạng thái cuối.
  - Kịch bản 2: gửi dồn 50 request tra cứu kho để xem Rate Limiting (429).
  - Kịch bản 3: dừng/bật lại container TMS qua Docker API. Khi bật lại,
    Dashboard tự chạy `nginx -s reload` trong container Gateway, vì Nginx
    giữ IP cũ của container sau khi restart (xem PROJECT_MEM mục 9).
  - Kịch bản 4: chuyển đổi dữ liệu POS cũ qua AI Service (cổng 3005).
    Mặc định AI Service chạy bằng bảng ánh xạ; bật LLM (Ollama local hoặc
    API tương thích OpenAI) theo hướng dẫn trong
    `services/ai-service/README.md`.

## Cách chạy

Cách A (khuyến nghị) — cùng Docker Compose với cả hệ thống:

```powershell
cd infra
docker compose up -d --build
```

Mở http://localhost:3000.

Cách B — chạy trên máy host (chỉ dùng khi các API cũng chạy trên host):

```powershell
cd services\dashboard
copy .env.example .env
npm install
npm start
```

Lưu ý ở cách B: phần trạng thái container sẽ báo không đọc được Docker,
vì Windows không có socket `/var/run/docker.sock`. Các phần còn lại
(số liệu, hàng đợi, kịch bản) vẫn chạy bình thường.

## API của Dashboard

| Endpoint | Mô tả |
|---|---|
| `GET /health` | Kiểm tra Dashboard còn sống |
| `GET /api/health` | Một bản snapshot đầy đủ (container, service, queue, số liệu) |
| `GET /api/events` | Luồng SSE, đẩy snapshot mới mỗi 3 giây |
| `POST /api/scenarios/create-order` | Tạo đơn hàng mẫu qua Gateway |
| `POST /api/scenarios/spam-stock` | Gửi dồn request tra cứu kho (mặc định 50) |
| `POST /api/scenarios/tms-down` | Dừng container TMS |
| `POST /api/scenarios/tms-up` | Bật lại TMS và reload Nginx |
| `POST /api/scenarios/dlq-peek` | Đọc thử message trong một hàng đợi DLQ |
| `POST /api/scenarios/ai-convert` | Gọi AI Service chuyển đổi dữ liệu |

## Lưu ý khi demo

- Sau khi chạy kịch bản 2 (gửi dồn 50 request), nên chờ khoảng 1 phút rồi
  mới tạo đơn hàng, vì Gateway đang chặn IP của Dashboard theo rate limit.
- Khi TMS đang dừng, đơn hàng mới vẫn được tiếp nhận (202) nhưng giữ trạng
  thái PROCESSING và message nằm lại trong hàng đợi `tms.order-created`.
  Bật lại TMS thì hàng đợi giảm dần về 0 và đơn chuyển CONFIRMED.
- Message vào DLQ rất hiếm với code hiện tại: consumer ghi nhận eventId
  vào bảng `processed_events` trước khi xử lý, nên một event lỗi sẽ bị
  coi là "đã xử lý" ở lần thử lại và không bao giờ tới DLQ. Muốn demo DLQ
  thật thì cần sửa thứ tự này (chỉ ghi nhận sau khi xử lý thành công).
  Xem PROJECT_MEM mục 15.
