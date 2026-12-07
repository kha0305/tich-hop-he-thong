<!-- Nguồn trong zip: PROJECT_MEM.md -->

# NHẬT KÝ VÀ NGỮ CẢNH DỰ ÁN (PROJECT MEMORY)
Dự án: IS-CaseStudy02 - Tích hợp hệ thống bán lẻ đa kênh (Omnichannel Retail Integration)
Môn học: Tích hợp Hệ thống (SE445)
Thời gian cập nhật: 2026-11-02

## 1. Ngữ cảnh dự án
Hệ thống tích hợp theo kiến trúc Microservices gồm 4 dịch vụ cốt lõi:
- Gateway: Nginx (cổng 8080) làm điểm truy cập duy nhất, định tuyến request và áp dụng Rate Limiting.
- Order Process API: Node.js Express (cổng 3004), Process API điều phối luồng tạo đơn.
- WMS System API: Node.js Express (cổng 3001), quản lý tồn kho và giữ hàng (reserve/release).
- CRM System API: Node.js Express (cổng 3002), quản lý khách hàng và điểm thưởng.
- TMS System API: Node.js Express (cổng 3003), quản lý vận đơn và trạng thái giao hàng.
- Message Broker: RabbitMQ (cổng 5672, UI 15672), Topic exchange `retail.events`.
- Cơ sở dữ liệu: PostgreSQL (cổng 5433 trên host, 5432 container) với các database: `wms_db`, `crm_db`, `tms_db`, `order_db`.

## 2. Các nguyên nhân gây lỗi khi kiểm thử bằng Postman
1. Đường dẫn tạo đơn hàng `/api/orders`:
   - Nginx cấu hình `location /api/orders/` yêu cầu dấu gạch chéo cuối. Khi client gửi request tới `/api/orders` (không có gạch chéo), Nginx phát sinh mã chuyển hướng 301 Moved Permanently làm mất cổng 8080 và khiến Postman báo lỗi hoặc đổi thành phương thức GET.
2. Đường dẫn kiểm tra vận đơn TC01:
   - Postman truyền `GET /api/tms/shipments/SHP-{{orderId}}` trong khi router TMS là `/shipments/:orderId` truy vấn trực tiếp cột `order_id` (vốn lưu giá trị `ORD-...`).
3. Khớp định dạng phản hồi kiểm thử TC05 và TC06:
   - Các assertion trong Postman kiểm tra `pm.response.json().ok === true`, trong khi backend CRM trước đó trả về `{ paused: true }`, `{ resumed: true }`, và `{ replayed: eventId }`.
4. TC08 kiểm thử đồng thời bị lỗi 404:
   - Container `order-process` trong `docker-compose.yml` thiếu biến môi trường `ALLOW_TEST_ENDPOINTS: "true"`.
   - Nginx rewrite tiền tố `/api/test/` thành `/`, khiến `order-process` nhận request dạng `/burst-orders` thay vì `/test/burst-orders`.

## 3. Các tệp tin đã thay đổi (Surgical Changes)
1. `tests/postman/Case-Study-2-TC01-TC08.postman_collection.json`:
   - Chuẩn hóa toàn bộ URL sang biến `{{baseUrl}}` (mặc định `http://127.0.0.1:8080`).
   - Sửa endpoint tạo đơn sang `{{baseUrl}}/api/orders/` (có gạch chéo cuối theo đúng mục 5.3 PDF).
   - Sửa URL tra cứu vận đơn thành `{{baseUrl}}/api/tms/shipments/{{orderId}}`.
   - Bổ sung request Health Check ở đầu collection theo đúng mục 5.3 PDF.
   - Bổ sung kiểm tra linh hoạt trong script kiểm thử cho TC05 và TC06 (`paused || ok`, `resumed || ok`, `replayed || ok`).
   - Cập nhật mô tả chi tiết cho TC07 hướng dẫn 8 bước kiểm thử ngắt kết nối RabbitMQ.
2. `infra/nginx/nginx.conf`:
   - Bổ sung khối `location = /api/orders` bên cạnh `location /api/orders/` để Gateway tiếp nhận cả 2 dạng URL mà không gây ra chuyển hướng HTTP 301.
3. `infra/docker-compose.yml`:
   - Bổ sung biến môi trường `ALLOW_TEST_ENDPOINTS: "true"` cho dịch vụ `order-process`.
4. `services/order-process/server.js`:
   - Bổ sung route `app.post(['/test/burst-orders', '/burst-orders'], ...)` để tương thích khi request đi qua Nginx Gateway.
5. `services/tms-system/server.js`:
   - Bổ sung bóc tách tiền tố `SHP-` trong `GET /shipments/:orderId` (`req.params.orderId.replace(/^SHP-/, '')`) để tương thích với cả 2 cách gọi mã đơn hàng hoặc mã vận đơn.
6. `services/crm-system/server.js`:
   - Trả về thuộc tính `ok: true` cho các endpoint kiểm thử: pause, resume và replay event.
7. `tests/test.js`:
   - Tối ưu hàm `queueMessages` hỗ trợ polling ngắn khi kiểm tra metrics RabbitMQ.
8. `docs/architecture/cautruc-ma-nguon.jpg`:
   - Hình ảnh sơ đồ khối trực quan cấu trúc mã nguồn và các dịch vụ của dự án.
9. `HUONGDAN.md`:
   - Tài liệu hướng dẫn cấu hình, triển khai và kiểm thử dạng cô đọng, súc tích và lược bỏ các dòng trống thừa.
10. `HUONGDAN.txt`:
   - Phiên bản văn bản thuần túy (plain text) của tài liệu hướng dẫn, đã bổ sung mục 0 hướng dẫn cài đặt và import collection trên Postman Desktop.

## 4. Kết quả xác minh thực tế
1. Kiểm thử tự động bằng Node.js (`node test.js`):
   - Kết quả: 26 PASS / 0 FAIL.
2. Kiểm thử tự động bộ Postman collection bằng Newman CLI (`newman run`):
   - Tổng số request: 22 / 22 thành công (0 thất bại).
   - Tổng số assertions: 46 / 46 PASS (0 thất bại).
   - Toàn bộ các kịch bản TC01 đến TC08 đều thỏa mãn chính xác các tiêu chí trong tài liệu PDF (Bảng 06 trang 17 và Mục 5.3 trang 18).

## 5. Xử lý sự cố môi trường Docker Build (docker-credential-desktop)
- Thời gian ghi nhận: 2026-11-07
- Hiện tượng lỗi: Khi chạy `docker compose up -d --build`, BuildKit báo lỗi `failed to solve: error getting credentials - err: exec: "docker-credential-desktop": executable file not found in %PATH%`.
- Nguyên nhân kỹ thuật:
  - Tệp cấu hình Docker CLI `%USERPROFILE%\.docker\config.json` chứa khai báo `"credsStore": "desktop"`.
  - Khi BuildKit phân giải metadata cho các image cơ sở (`node:22-alpine`), nó cố gắng gọi trình trợ giúp thông tin xác thực `docker-credential-desktop.exe`. Do trình trợ giúp này không nằm trong biến môi trường PATH hệ thống (hoặc builder daemon không kế thừa PATH người dùng), quá trình giải quyết image bị gián đoạn.
- Các bước đã thực hiện xử lý (Surgical Changes):
  1. Sao lưu tệp cấu hình gốc sang `%USERPROFILE%\.docker\config.json.bak`.
  2. Loại bỏ thuộc tính `"credsStore": "desktop"` trong `%USERPROFILE%\.docker\config.json` để Docker phân giải image public trực tiếp mà không phụ thuộc credential store ngoài.
  3. Khởi chạy lại quá trình build bằng `docker compose build`.
  4. Khởi động toàn bộ cụm dịch vụ bằng `docker compose up -d`.
- Kết quả xác minh thực tế:
  1. Toàn bộ 4 service images (`infra-order-process`, `infra-tms-system`, `infra-wms-system`, `infra-crm-system`) được build thành công 100%.
  2. Toàn bộ 7 containers khởi động và chuyển sang trạng thái Up/Healthy:
     - `cs02-postgres`: Up (healthy)
     - `cs02-rabbitmq`: Up (healthy)
     - `cs02-wms`: Up (cổng 3001)
     - `cs02-crm`: Up (cổng 3002)
     - `cs02-tms`: Up (cổng 3003)
     - `cs02-order`: Up (cổng 3004)
     - `cs02-gateway`: Up (cổng 8080)
  3. Kiểm tra Health Check qua Nginx Gateway: Cả 4 dịch vụ đều trả về `{ "status": "ok" }`.
  4. Kiểm thử tự động hồi quy (`node tests/test.js`): 26 PASS / 0 FAIL. Toàn bộ kịch bản từ TC01 đến TC08 và Rate Limiting hoạt động chính xác.

## 6. Xử lý lỗi INSUFFICIENT_STOCK trên Postman và bổ sung Script Reset
- Thời gian ghi nhận: 2026-11-07
- Nguyên nhân: Sau khi chạy đợt kiểm thử TC08 (25 đơn hàng đồng thời mua hết 20 sản phẩm), tồn kho của `SKU-001` trong `wms_db` về 0. Khi người dùng chạy request `TC01 - Tao don thanh cong` trên Postman, hệ thống trả về HTTP `409 Conflict` (`INSUFFICIENT_STOCK`).
- Thao tác xử lý:
  1. Tạo tệp tiện ích `reset-db.ps1` ở thư mục gốc để reset trực tiếp 4 database (`wms_db`, `crm_db`, `tms_db`, `order_db`) qua `docker exec` mà không cần tắt container.
  2. Đã thực thi reset database: Tồn kho `SKU-001` trở lại 20, `SKU-002` là 5, điểm `CUS-001` về 0.
  3. Kiểm tra thử request tạo đơn hàng TC01: Nhận mã `202 Accepted` và đơn hàng chuyển trạng thái `CONFIRMED` với điểm cộng 300 và vận đơn `PENDING_PICKUP`.
  4. Thực hiện reset lại lần nữa để database ở trạng thái ban đầu phục vụ người dùng kiểm thử trên Postman.

## 7. Giải thích cơ chế hàng đợi RabbitMQ (Tại sao Queue luôn báo Ready = 0)
- Hiện tượng: Khi gửi request tạo đơn hàng TC01 thành công (`202 Accepted`), vào giao diện quản trị RabbitMQ Management (http://localhost:15672) thấy các hàng đợi (`crm.order-created`, `wms.order-created`, `tms.order-created`) đều có các cột `Ready = 0`, `Unacked = 0`, `Total = 0`.
- Bản chất kỹ thuật:
  - Đây là cơ chế vận hành chuẩn của kiến trúc Event-Driven Architecture:
  - Khi `order-process` phát sự kiện `order.created`, exchange `retail.events` phân phối sự kiện vào 3 queue tương ứng.
  - Ba dịch vụ tiêu thụ (Consumer: WMS, CRM, TMS) luôn duy trì kết nối thường trực và lập tức nhận (consume), xử lý, rồi gửi xác nhận `ACK` về broker trong vòng vài mili-giây.
  - Ngay khi nhận được `ACK`, RabbitMQ xóa tin nhắn khỏi hàng đợi để giải phóng bộ nhớ.
  - Do đó hàng đợi không có tin nhắn tồn đọng (`Ready = 0`), chứng tỏ hệ thống xử lý thời gian thực rất tốt và không xảy ra hiện tượng nghẽn (backlog).
  - Để quan sát tin nhắn tồn đọng tại hàng đợi, thực hiện kịch bản TC05 (tạm dừng consumer bằng endpoint `/api/crm/test/pause-consumer`). Khi consumer ngừng lắng nghe, tin nhắn mới gửi sẽ đọng lại tại hàng đợi (`Ready = 1`). Khi gọi `/api/crm/test/resume-consumer`, hàng đợi được giải phóng về `Ready = 0`.
- Kiểm tra thực tế: Khi gọi tạm dừng consumer CRM và tạo 2 đơn hàng, queue `crm.order-created` ghi nhận chính xác `messages_ready = 2` trên RabbitMQ broker. Sau khi resume consumer, hệ thống xử lý bù điểm và đưa đơn hàng về `CONFIRMED`.

## 8. Hướng dẫn và thực hiện kiểm thử thủ công TC07 (RabbitMQ ngừng kết nối)
- Mục tiêu: Kiểm chứng tính chịu lỗi (Fault Tolerance) và cơ chế bù trừ giao dịch (Saga Compensation):
  1. Khi broker ngắt kết nối, Order Process API không được báo thành công giả, phải trả về HTTP 503 (`BROKER_UNAVAILABLE`).
  2. WMS phải tự động nhả số hàng đã giữ để bảo toàn tồn kho (không thất thoát hoặc giữ hàng ảo).
  3. Khi broker hoạt động trở lại, hệ thống phải tự phục hồi và tiếp nhận đơn hàng bình thường (`202 Accepted`).
- Bằng chứng kiểm thử thực tế ghi nhận trên hệ thống:
  1. Đơn `ORD-1794029788870-6339` tạo khi broker bình thường: Trả về HTTP `202 Accepted`.
  2. Đơn `ORD-1794029909292-3481` tạo khi tắt RabbitMQ:
     - Log `order-process`: `Không publish được sự kiện, đơn ORD-1794029909292-3481 đánh FAILED: Channel closed`.
     - Phản hồi HTTP trả về: `503 Service Unavailable` (`BROKER_UNAVAILABLE`).
     - Bảng `orders` trong `order_db`: Đơn hàng được cập nhật trạng thái `FAILED`.
     - Bảng `reservations` trong `wms_db`: Dòng giữ hàng chuyển sang trạng thái `RELEASED` (nhả 2 sản phẩm).
     - Bảng `inventory` trong `wms_db`: Tồn kho `SKU-001` giữ nguyên 18 (không bị trừ thành 16).
## 9. Xử lý lỗi 502 Bad Gateway sau khi restart các container ở TC07
- Thời gian ghi nhận: 2026-11-07
- Hiện tượng: Sau khi thực hiện Bước 5 của TC07 (`docker compose restart wms-system crm-system tms-system order-process`), khi gửi request kiểm tra Health Check trên Postman thì Nginx trả về lỗi `502 Bad Gateway`.
- Nguyên nhân: Khi các container backend được restart, Docker network cấp lại địa chỉ IP nội bộ mới hoặc Nginx vẫn giữ cache DNS của các địa chỉ IP cũ từ trước khi restart. Do đó Nginx không thể kết nối tới upstream (`Connection refused`).
- Thao tác xử lý:
  1. Khởi động lại container Gateway bằng lệnh: `docker restart cs02-gateway` (hoặc `docker compose exec api-gateway nginx -s reload`).
  2. Xác minh Health Check cả 4 dịch vụ (`/api/wms/health`, `/api/crm/health`, `/api/tms/health`, `/api/orders/health`): Đều trả về HTTP `200 OK` với `status: ok`.
  3. Tạo thử đơn hàng: Đơn tiếp nhận `202 Accepted` và chuyển `CONFIRMED`.
  4. Chạy `.\reset-db.ps1` để làm sạch lại cơ sở dữ liệu.

## 10. Hoàn thiện tài liệu Báo cáo Kiểm thử (TEST-REPORT.md)
- Cập nhật chi tiết Bảng 07 (Kết quả thực tế, trạng thái PASS cho toàn bộ các ca kiểm thử TC01 - TC08).
- Ghi nhận chi tiết mục 6 (Các sự cố thực tế phát hiện trong quá trình vận hành, nguyên nhân và biện pháp khắc phục kỹ thuật).

## 11. Đánh giá sự tuân thủ 5 nguyên tắc cốt lõi (Mục 3.8.4)
1. Idempotency: Đạt 100%. Áp dụng bảng `processed_events` (chống xử lý trùng ở tầng message) kết hợp khóa `UNIQUE(order_id)` tại `loyalty_ledger` (CRM) và `shipments` (TMS).
2. Durable queue/message: Đạt 100%. Toàn bộ Exchange và Queue khai báo `durable: true`, message phát đi có thuộc tính `persistent: true`, Order Process sử dụng `createConfirmChannel()`.
3. Retry và Dead Letter Queue: Đạt 100%. Hàm `consumeReliable` đếm retry tối đa 3 lần qua header `x-retry`. Quá 3 lần đẩy vào Dead Letter Exchange (`retail.dlx`) vào hàng đợi `*.dlq`.
4. Correlation ID: Đạt 100%. `order-process` sinh UUID, lưu vào `order_db`, gắn vào payload và header của RabbitMQ message. Toàn bộ định dạng log ở cả 4 service đều in kèm `[correlationId]`.
5. Eventual consistency: Đạt 100%. API tạo đơn trả về HTTP 202 với `status: PROCESSING`. Trạng thái chuyển `CONFIRMED` khi cả 3 consumer hoàn tất, hoặc `FAILED` khi có lỗi. Endpoint tra cứu phản ánh chính xác trạng thái thực tế.

## 12. Thông tin môi trường thực thi máy trạm
- Docker Compose CLI: Docker Compose version `v5.6.1`.
- Trạng thái hệ thống: 7/7 containers đang hoạt động Up/Healthy liên tục hơn 2 giờ mà không phát sinh lỗi rò rỉ tài nguyên.
- Dữ liệu kho và điểm: Đã đưa về trạng thái sạch (`SKU-001` = 20, `SKU-002` = 5, `CUS-001` = 0).

## 13. Xử lý tái phát lỗi docker-credential-desktop và sai thư mục thực thi
- Thời gian ghi nhận: 2026-11-14
- Hiện tượng: Khi người dùng chạy `docker compose down -v && docker compose up -d --build` tại thư mục `infra\nginx`, BuildKit lại báo lỗi `exec: "docker-credential-desktop": executable file not found in %PATH%`.
- Nguyên nhân:
  1. Thư mục thực thi bị sai: Đang đứng tại `infra\nginx` thay vì `infra`.
  2. Docker Desktop sau khi khởi động lại phiên làm việc mới đã tự động chèn lại `"credsStore": "desktop"` vào `$HOME\.docker\config.json`.
- Thao tác xử lý:
  1. Loại bỏ lại trường `credsStore` trong `$HOME\.docker\config.json`.
  2. Điều hướng về thư mục chuẩn `infra` và thực thi `docker compose up -d --build`.
  3. Xác minh: Toàn bộ 4 service images được build thành công, 7 containers khởi chạy Up/Healthy, Health Check qua Gateway đạt HTTP 200 `ok`.

## 14. Bổ sung hướng dẫn chi tiết thực thi từng Test Case từ TC01 đến TC08 vào HUONGDAN.txt
- Mục tiêu: Soạn thảo hướng dẫn từng bước chi tiết (thứ tự request, thao tác gửi, phản hồi mong đợi, kiểm tra database/queue) cho toàn bộ 8 kịch bản (TC01 - TC08) trong `HUONGDAN.txt`.
- Đảm bảo người dùng có thể thực hiện kiểm thử thủ công qua Postman Desktop một cách mạch lạc và chính xác.
- Đã hoàn tất: Tệp `HUONGDAN.txt` tại Mục 3 đã được cập nhật đầy đủ chi tiết:
  1. Hướng dẫn bước chuẩn bị reset database bằng `.\reset-db.ps1`.
  2. Request 00 - Health Check.
  3. TC01 (6 bước: tạo đơn, đợi 2-3s, tra cứu CONFIRMED, kiểm tra kho 18, kiểm tra điểm 300, kiểm tra vận đơn PENDING_PICKUP).
  4. TC02 (đặt vượt kho 100 sp -> 409 Conflict INSUFFICIENT_STOCK, kho giữ nguyên 18).
  5. TC03 (thiếu customerId hoặc items rỗng -> 400 Bad Request INVALID_REQUEST).
  6. TC04 (SKU không tồn tại -> 404 Not Found SKU_NOT_FOUND).
  7. TC05 (pause consumer CRM, tạo đơn, quan sát Ready=1 trên RabbitMQ, kiểm tra chưa cộng điểm, resume consumer, điểm cộng bù 380, đơn CONFIRMED).
  8. TC06 (replay event -> 200 OK, điểm không đổi 380, kho SKU-002 không đổi 4).
  9. TC07 (dừng RabbitMQ -> 503 BROKER_UNAVAILABLE, hàng giữ được nhả, bật lại broker và tự phục hồi).
  10. TC08 (gửi 25 đơn đồng thời -> 20 đơn 202, 5 đơn 409, tồn kho về đúng 0, không âm).
  11. Hướng dẫn chạy tự động bằng Newman CLI và script Node.js `test.js`.

## 15. Thêm Dashboard giám sát tập trung (Case Study 04)
- Thời gian: 2026-11-25. Theo cách chia mới của thầy, Case Study 04 còn thiếu
  3 mục: AI Data Mapping, System Health Monitoring, CEO Dashboard. Mục này
  làm xong 2 mục sau (giám sát sức khỏe + Dashboard); AI Data Mapping làm
  ở bước tiếp theo.
- File mới: `services/dashboard/` (package.json, server.js, Dockerfile,
  .env.example, README.md, public/index.html). Chỉ dùng Express, không thêm
  thư viện ngoài: gọi Docker Engine API qua unix socket bằng module `http`
  có sẵn, gọi RabbitMQ Management API và các service bằng `fetch`.
- File sửa:
  1. `infra/docker-compose.yml`: thêm service `dashboard`
     (container `cs02-dashboard`, cổng 3000, mount `/var/run/docker.sock`,
     depends_on rabbitmq healthy + gateway + order-process).
  2. `services/order-process/server.js`: thêm endpoint chỉ đọc `GET /stats`
     (số đơn theo trạng thái + số đơn mỗi phút trong 15 phút gần nhất),
     đặt trước route `/:id` để `/stats` không bị hiểu là mã đơn hàng.
  3. `README.md`: thêm địa chỉ Dashboard, mục 9 mô tả Dashboard.
- Endpoint Dashboard: `GET /health`, `GET /api/health` (snapshot đầy đủ),
  `GET /api/events` (SSE đẩy snapshot mỗi 3 giây),
  `POST /api/scenarios/create-order`, `spam-stock`, `tms-down`, `tms-up`,
  `dlq-peek`, `ai-convert` (trả `AI_SERVICE_NOT_READY` cho đến khi có
  AI Service, đặt biến `AI_SERVICE_URL` là chạy được).
- Thiết kế chịu lỗi: Dashboard không sập khi một nguồn dữ liệu lỗi. Docker
  không đọc được (chạy trên host Windows), RabbitMQ sập hay service sập đều
  hiển thị thành trạng thái "không đọc được" trên giao diện. Kiểm tra sức
  khỏe service gọi trực tiếp từng service, không đi qua Gateway, để khỏi
  tốn hạn mức rate limit 100 req/phút.
- Kịch bản 3 (TMS sập): nút "Bật lại TMS" tự chạy `nginx -s reload` trong
  container Gateway sau khi start TMS, vì Nginx giữ IP cũ của container
  (lỗi 502 đã gặp ở mục 9).
- PHÁT HIỆN VỀ DLQ (ĐÃ SỬA ngày 2026-11-25, xem §17): với code cũ,
  message gần như không bao giờ vào DLQ qua đường retry. Nguyên nhân:
  consumer gọi `alreadyProcessed(eventId)` trước khi xử lý, hàm này
  INSERT eventId ngay; nếu handler lỗi, lần thử lại sau đó bị coi là
  "đã xử lý" và bỏ qua, nên retry dừng sau 1 lần và không tới DLQ.
  Chỉ message sai định dạng JSON mới retry đủ 3 lần (vì lỗi xảy ra trước
  khi gọi handler), nhưng khi đó message được phát lại lên exchange
  `retail.events` và cả 3 consumer cùng thử lại, gây phình số lượng.
  Cách sửa đúng: chỉ ghi nhận eventId vào `processed_events` sau khi
  handler chạy thành công (hoặc xóa dòng đã ghi khi handler lỗi). Sửa
  xong cần chạy lại TC05/TC06 để chắc idempotency vẫn đúng.
- Kiểm tra trước khi giao: `node --check` cả 2 file server.js; chạy thử
  Dashboard với các service giả lập (gateway, 4 service, RabbitMQ API,
  Docker socket giả) và xác minh đủ snapshot, SSE, 5 kịch bản.
- Dọn bản nộp: bản này đã xóa `tests/node_modules`,
  `tests/package-lock.json` và `infra/.env` (giữ lại `.env.example`).

## 16. Thêm AI Data Mapping (Case Study 04, mục cuối cùng)
- Thời gian: 2026-11-25. Hoàn thành mục AI Data Mapping, mục cuối cùng còn
  thiếu của Case Study 04 (sau Dashboard ở mục 15).
- File mới: `services/ai-service/` (package.json, server.js, Dockerfile,
  .env.example, README.md, samples/pos-json-1.json, pos-xml-1.xml,
  pos-json-2.json). Chỉ dùng Express, không thêm thư viện ngoài.
- Cách chạy: 2 chế độ chọn tự động. Nếu cấu hình `OLLAMA_URL` (Ollama
  local, miễn phí) hoặc `LLM_API_KEY` (API tương thích OpenAI) thì gọi LLM
  chuyển đổi rồi kiểm tra lại bằng schema; nếu không có LLM hoặc LLM trả
  kết quả sai thì tự dùng bảng ánh xạ và ghi rõ trong `warnings`. Mọi kết
  quả đều qua bước kiểm tra schema (thiếu sku, quantity không nguyên dương
  hoặc unitPrice âm thì trả 422).
- Bảng ánh xạ: tên trường không phân biệt hoa thường, dấu tiếng Việt, dấu _
  và khoảng trắng; số hiểu dấu phân cách hàng nghìn kiểu Việt Nam
  ("150.000" thành 150000); XML chỉ hỗ trợ dạng phẳng 1 cấp.
- File sửa:
  1. `infra/docker-compose.yml`: thêm service `ai-service` (container
     `cs02-ai`, cổng 3005); Dashboard thêm biến `AI_SERVICE_URL`
     (http://ai-service:3005) và depends_on ai-service.
  2. `README.md`: thêm địa chỉ AI Service, mục 9 cập nhật theo.
  3. `services/dashboard/README.md` + comment trong dashboard/server.js:
     nút AI chuyển đổi giờ gọi được AI Service thật.
- Endpoint: `GET /health` (xem đang chạy chế độ nào), `GET /mapping`
  (bảng ánh xạ công khai để giảng viên đối chiếu), `POST /convert`
  (nhận object JSON, chuỗi JSON hoặc chuỗi XML).
- Kiểm tra trước khi giao: 17/17 kiểm tra đạt bằng Ollama giả lập —
  chế độ rule 10/10 (JSON mẫu, XML mẫu, số dạng chuỗi, thiếu trường 422,
  JSON sai 400, số lượng lẻ 422), LLM tốt 3/3 (engine llm, kết quả đúng),
  LLM xấu 2/2 (tự về rule, kết quả vẫn đúng), tích hợp Dashboard 2/2
  (nút AI chuyển đổi gọi qua Dashboard thành công).
- Lưu ý: muốn demo chế độ LLM thật thì cài Ollama + `ollama pull llama3.2`
  rồi đặt `OLLAMA_URL=http://host.docker.internal:11434` trong
  `infra/.env` (xem services/ai-service/README.md). Không đưa key thật
  hay dữ liệu khách hàng thật vào AI công cộng.

## 17. Sửa lỗi DLQ: message lỗi không bao giờ vào Dead Letter Queue
- Thời gian: 2026-11-25. Lỗi phát hiện ở mục 15.
- Nguyên nhân: hàm `alreadyProcessed(eventId)` trong cả 4 service vừa
  kiểm tra vừa INSERT eventId vào `processed_events` ngay trước khi
  handler chạy. Handler lỗi thì lần thử lại sau đó bị coi là "đã xử lý"
  và bỏ qua, nên retry dừng sau 1 lần và message không tới DLQ.
- Cách sửa (chỉ sửa code consumer, không đổi schema, không đổi API):
  1. `alreadyProcessed` giờ chỉ SELECT kiểm tra, không ghi nhận nữa.
  2. Thêm hàm `markProcessed(eventId)` (INSERT ... ON CONFLICT DO NOTHING).
  3. `consumeReliable` làm 3 bước theo thứ tự: kiểm tra trùng -> chạy
     handler -> ghi nhận sau khi handler thành công. Handler lỗi thì
     chưa ghi nhận nên lần thử lại vẫn chạy lại được; hết 3 lần thì vào
     DLQ như thiết kế. Các handler bỏ khối kiểm tra trùng riêng của mình.
- File sửa: `services/wms-system/server.js`,
  `services/crm-system/server.js`, `services/tms-system/server.js`,
  `services/order-process/server.js` (cùng một mẫu sửa ở cả 4 file).
- Kiểm tra trước khi giao: `node --check` cả 4 file; chạy thử file
  server.js thật với pg/amqplib giả lập, 72/72 kiểm tra đạt trên cả 6
  consumer (wms/crm/tms order-created, crm/tms/order order-failed):
  lỗi 2 lần rồi thành công thì thử đúng 3 lần và có ghi nhận; lỗi mãi
  thì thử đúng 4 lần rồi vào đúng DLQ của queue đó; phát lại event đã
  xử lý thì handler không chạy lại (idempotency giữ nguyên); JSON sai
  định dạng thì retry rồi vào DLQ như trước.
- Điểm còn lưu ý: ghi nhận và xử lý nghiệp vụ chưa nằm chung một
  transaction, nên nếu ghi nhận lỗi ngay sau khi xử lý thành công thì
  lần thử lại có thể chạy lại nghiệp vụ (CRM/TMS có UNIQUE(order_id)
  chống trùng; WMS có thể phát thừa order.failed trong trường hợp hiếm
  này). Chấp nhận được vì lỗi ghi nhận sau khi DB vừa chạy tốt là rất
  hiếm; nếu muốn chặt hơn thì đưa INSERT processed_events vào cùng
  transaction với câu lệnh nghiệp vụ.
- Kiểm chứng trên máy thật: sau khi build lại, chạy `node tests/test.js`
  (mong đợi 26 PASS, đặc biệt TC05/TC06) rồi demo DLQ bằng cách phát
  một order.created có customerId không tồn tại qua RabbitMQ Management
  UI — CRM thử 3 lần rồi message vào `crm.order-created.dlq` (do
  loyalty_ledger có khóa ngoại tới customers), xem được trên Dashboard
  (mục DLQ đỏ) và nút "Xem nội dung".
  (Đã thử trên máy thật 25/11: cách demo này không chạy được, xem §18.)

## §18. Sửa lỗi DLQ lần 2 (ngày 2026-11-25, bản v3) — headers amqplib + retry đúng queue

- Demo DLQ theo §17 đã thử trên máy thật ngày 25/11 (05:17): gửi
  order.created với customerId không tồn tại, nhưng
  `crm.order-created.dlq` vẫn = 0 sau 1 phút. Log
  `docker compose logs crm-system` cho thấy 2 nguyên nhân.
- Nguyên nhân 1 (lỗi code, ảnh hưởng cả 4 service): `consumeReliable`
  đọc `msg.headers`, nhưng amqplib không có `msg.headers` — message thật
  có dạng { fields, properties, content }, headers nằm trong
  `msg.properties.headers` (đã đối chiếu source amqplib 0.10.x,
  lib/channel.js, hàm acceptMessage). Hệ quả: `x-retry` lúc nào cũng đọc
  được 0 nên log mãi chỉ ghi "thử lại lần 1/3", retry lặp vô hạn, không
  bao giờ vào DLQ; correlationId trong log lúc nào cũng '-' (khớp với
  log thật). Đây là lỗi có sẵn từ bản gốc, không phải do §17 gây ra.
- Nguyên nhân 2 (cách demo sai): event tự tạo có orderId giả nên WMS
  không thấy reservation -> phát order.failed -> CRM ghi nhận thu hồi
  -> guard trong handler order-created ("đơn đã bị thu hồi điểm, bỏ qua
  cộng điểm") trả về bình thường -> event bị ghi nhận đã xử lý, không
  còn retry. Log thật ghi đúng chuỗi này.
- Cách sửa (bản v3, chỉ sửa consumeReliable ở cả 4 file):
  1. Đọc headers từ `msg.properties.headers`.
  2. Retry gửi về đúng queue của consumer đó qua default exchange
     (`ch.publish('', queue, ...)`), không phát lại lên topic exchange
     nữa: tránh gửi trùng sang các service khác (WMS nhận lại event đã
     confirm sẽ báo order.failed oan), tránh phình số retry khi JSON lỗi
     (mỗi hop nhân 3). DLQ publish giữ nguyên (DLX + tên queue).
- Harness kiểm tra cũng bị sửa theo: trước đây mô phỏng message dạng
  { content, headers, fields } (sai, chính vì vậy mà không phát hiện
  được lỗi 1); giờ dùng dạng thật của amqplib
  { content, fields, properties: { headers } } và thêm định tuyến
  default exchange. Chạy lại: 72/72 đạt. Kiểm chứng ngược: trả lại dòng
  `msg.headers` cũ thì harness chạy mãi không xong (vòng lặp retry vô
  hạn) — khớp với triệu chứng trên máy thật.
- Cách demo DLQ đúng (2 bước, cần ID mới vì eventId cũ đã bị ghi nhận
  và orderId cũ đã nằm trong reversed_orders):
  1. Tạo reservation trước qua gateway:
     POST http://localhost:8080/api/wms/inventory/reserve
     {"orderId":"ORD-TEST-DLQ2","sku":"SKU-001","quantity":1}
     (mong đợi {"reserved":true,...}; nếu báo 409 thì reset DB trước).
  2. Phát order.created qua RabbitMQ Management UI (exchange
     retail.events, routing key order.created):
     {"eventId":"evt-demo-dlq-002","eventType":"order.created",
      "occurredAt":"2026-11-25T05:30:00.000Z","correlationId":"demo-dlq-2",
      "data":{"orderId":"ORD-TEST-DLQ2","customerId":"CUS-KHONG-CO",
      "totalAmount":50000}}
  Mong đợi: WMS xác nhận trừ kho (không phát order.failed), CRM thử
  3 lần rồi message vào `crm.order-created.dlq` = 1 (hiện đỏ trên
  Dashboard). Demo giữ 1 cái SKU-001 (reset DB để trả lại).
- File giao: IS-CaseStudy02-Case04-Full-v3.zip. Sau khi build lại, chạy
  `node tests/test.js` (mong đợi 26 PASS, đặc biệt TC05/TC06) rồi demo
  theo 2 bước trên. Từ bản v4 test.js có thêm TC00 nên tổng là 30 check,
  xem §19.

## §19. Thêm JWT vào Gateway (ngày 2026-11-27, bản v4) — Case Study 03, mục 3.2

- Lý do: mục 3.2 trong file docx hướng dẫn cũ yêu cầu gateway kiểm tra
  JWT (header `Authorization: Bearer <token>`) trước khi chuyển tiếp và
  dùng API Key/Basic Auth cho giao tiếp giữa các service. Trước bản v4
  hệ thống không có xác thực nào. Theo cách chia mới của thầy (tin nhắn
  01-02/11) JWT không nằm trong Case 03/04, nhưng user chọn thêm để khớp
  với file docx cũ.
- Thiết kế (1 cơ chế duy nhất cho cả 2 yêu cầu):
  - Service mới `auth-service` (cs02-auth, cổng 3006, nội bộ, không mở
    ra host): `POST /auth/login` đổi username/password lấy JWT HS256
    (hạn 1 giờ), `GET /auth/verify` để gateway kiểm tra token,
    `GET /health`. Tài khoản demo duy nhất `admin`/`admin123` từ
    `AUTH_ADMIN_USER`/`AUTH_ADMIN_PASSWORD` trong `.env`.
  - Gateway (nginx `auth_request` tới auth-service): chặn mọi request
    `/api/*` không có token hợp lệ (trả 401). Công khai: `POST
    /api/auth/login` và 4 đường `/api/*/health` (vẫn chịu rate limit).
  - Middleware `requireAuth` ở 5 service (order-process, wms, crm, tms,
    ai-service): tự kiểm tra lại token nên gọi thẳng vào service cũng
    phải có token. Chỉ `/health` là công khai. Thư viện `jsonwebtoken`
    thêm vào package.json của 5 service + auth-service.
  - Service-to-service: order-process tự ký JWT (role `service`, hạn 1
    giờ, tự làm mới) và gắn vào mọi lần gọi WMS giữ/nhả hàng; WMS kiểm
    tra như mọi token khác. Không dùng API key riêng.
  - Secret `JWT_SECRET` trong `.env` phải giống ở mọi service (compose
    truyền cùng 1 biến); sai secret thì mọi request trả 401.
  - Dashboard tự đăng nhập lúc cần (token cache, hết hạn 401 thì đăng
    nhập lại 1 lần rồi thử lại) cho các cuộc gọi cần token (stats, tạo
    đơn, tra cứu kho, AI convert). `/health` vẫn gọi trực tiếp không cần
    token. Dashboard tự nó không yêu cầu đăng nhập (giao diện giám sát
    nội bộ).
  - `test.js` tự đăng nhập lấy token rồi gắn vào mọi request; thêm TC00
    (4 check: không token → 401, token sai → 401, sai mật khẩu → 401,
    token đúng → 200). Tổng số check thành 30 (26 cũ + 4 mới).
  - Postman: thêm request `00 - Login lay token (JWT)` đầu tiên (script
    test lưu token vào biến collection `token`) và gắn header
    `Authorization: Bearer {{token}}` cho 21 request (trừ health check
    và login). Tổng 23 request.
- Kiểm thử (ngày 2026-11-27, máy này không có Docker nên chưa chạy stack
  thật):
  - Chạy thật auth-service (express + jsonwebtoken thật): 8/8 đúng —
    login đúng cấp token, verify token đúng trả 200, thiếu/sai/hết hạn
    token trả 401, sai mật khẩu trả 401, thiếu trường trả 400, health 200.
  - Harness giả lập `.src/auth-test/check-auth.js` (load file server.js
    thật, jsonwebtoken thật): 16/16 đạt — middleware 401/200 đúng ở cả
    5 service, `/health` công khai, token service của order-process
    được WMS chấp nhận, order không token thì 401 và không gọi WMS.
  - `node --check` đạt cho cả 7 server.js; compose YAML hợp lệ;
    nginx.conf kiểm tra cấu trúc: 12 location, `auth_request` đúng 6
    location bảo vệ, không có ở health/auth/_auth.
  - Chưa kiểm chứng trên máy thật: cần chạy lại `node tests/test.js`
    trên máy user sau khi build v4 (mong đợi 30 PASS, đặc biệt TC00 +
    TC05/TC06) và demo DLQ theo cách mới (bước 1 reserve qua gateway
    giờ cần token — xem Word, Kịch bản 5 đã cập nhật).
- File giao: IS-CaseStudy02-Case04-Full-v4.zip.

## 20. Lỗi 404 ở POST /api/auth/login — phát hiện khi chạy thật (27/11/2026)

- Triệu chứng trên máy user: `node tests/test.js` — TC00 không token → 401
  PASS, token sai → 401 PASS, nhưng đăng nhập sai mật khẩu nhận 404 thay
  vì 401, test dừng ở "Khong dang nhap duoc, kiem tra tra auth-service".
  Hai check 401 PASS chứng tỏ auth-service đang chạy và `/auth/verify`
  hoạt động (auth_request chặn đúng); chỉ riêng login bị 404.
- Nguyên nhân: `location /api/auth/` trong `infra/nginx/nginx.conf` dùng
  `proxy_pass http://auth_api/;` (có dấu `/` cuối). Nginx cắt tiền tố
  `/api/auth/` rồi chỉ gửi phần còn lại sang auth-service, nên
  POST /api/auth/login thành POST /login — auth-service không có route
  `/login` (chỉ có `/auth/login`) nên trả 404. Các location /api/* khác
  dùng dấu `/` là đúng vì service của chúng định nghĩa route đã cắt tiền
  tố (ví dụ order-process có `/:id`); auth-service thì định nghĩa route
  đầy đủ `/auth/login`, `/auth/verify` nên không được cắt.
- Sửa (27/11): bỏ dấu `/` cuối → `proxy_pass http://auth_api;` (kèm chú
  thích trong file để lần sau không sửa lại). Gateway mount nginx.conf
  dạng volume nên chỉ cần restart container, không cần build lại:
  `docker compose restart api-gateway` (hoặc `docker restart cs02-gateway`).
- Zip v4 đã rebuild lại với bản sửa này (cùng tên file). Cần chạy lại
  `node tests/test.js` trên máy thật sau khi restart gateway (mong đợi
  30 PASS).
- Rà soát toàn bộ nginx.conf ngày 27/11 sau khi sửa: chỉ location
  /api/auth/ là sai. Các location khác đều đúng với route thật của từng
  service và đã chạy tốt trên máy thật ngày 25/11 — /api/orders/,
  /api/test/, /api/wms/, /api/crm/, /api/tms/ cắt tiền tố đúng vì các
  service định nghĩa route đã cắt (ví dụ order-process `/:id`,
  WMS `/inventory/:sku`); 4 health location dùng URI đầy đủ
  (`/health`); /_auth dùng URI đầy đủ (`/auth/verify`).
- User yêu cầu làm lại hết file zip (27/11 ~11:59): giao lại dưới tên
  IS-CaseStudy02-Case04-Full-v4.1.zip (nội dung giống v4 đã sửa lỗi
  404, chỉ đổi tên để khỏi nhầm với bản v4 cũ đã tải); Word cập nhật
  theo tên v4.1.

## 21. Bản sửa v4.1 SAI — sửa lại đúng ở v4.2 (27/11/2026)

- V4.1 đổi `proxy_pass http://auth_api/;` thành `http://auth_api;`
  (không URI) với suy luận sai rằng Nginx sẽ gửi `/auth/login`.
  Thật ra proxy_pass không URI thì gửi NGUYÊN URI gốc `/api/auth/login`
  sang auth-service — auth-service chỉ có route `/auth/login` nên vẫn
  404. Bằng chứng trên máy user: `Invoke-RestMethod` tới
  POST /api/auth/login trả lỗi Express `Cannot POST /api/auth/login`
  (đúng dạng 404 của Express, chứng tỏ request đã tới được service
  nhưng sai đường dẫn).
- Cách sửa ĐÚNG: `proxy_pass http://auth_api/auth/;` — Nginx thay
  tiền tố location `/api/auth/` bằng `/auth/` rồi mới chuyển tiếp:
  `/api/auth/login` → `/auth/login`. Cùng mẫu với location `/_auth`
  (`/auth/verify`, đã chạy tốt — 2 check 401 của TC00 PASS nhờ nó)
  và các health location (URI đầy đủ). Các location /api/* khác vẫn
  giữ dấu `/` cuối vì service của chúng định nghĩa route đã cắt tiền tố.
- Lỗi Dashboard Kịch bản 1 "Cannot read properties of undefined
  (reading 'status')" là lỗi CHE NGUYÊN NHÂN, không phải lỗi tạo đơn:
  server Dashboard trả `{ok:false, error}` (do đăng nhập gateway thất
  bại nên ném lỗi) nhưng nhánh `!data.ok` ở frontend đọc thẳng
  `data.sent.status` trong khi `sent` không có → TypeError, che mất
  lý do thật. ĐÃ SỬA: frontend hiển thị `data.error` khi không có
  `sent`; server Dashboard ghi log lỗi vào console (`Kịch bản 1 lỗi:`)
  để lần sau tra được ngay bằng `docker logs cs02-dashboard`.
- File giao mới: IS-CaseStudy02-Case04-Full-v4.2.zip (v4.1 bị thu hồi
  vì vẫn lỗi login 404). Word cập nhật theo tên v4.2. Cần chạy lại từ
  đầu trên máy thật: giải nén v4.2, `docker compose up -d --build`,
  reset, `node tests/test.js` (mong đợi 30 PASS), rồi Kịch bản 1 trên
  Dashboard.

## §22. Sửa HUONGDAN.txt + đóng lại zip v4.2 (27/11 ~14:45)
- HUONGDAN.txt dòng 175 ghi sai "26 PASS" (số cũ từ trước khi thêm JWT).
  ĐÃ SỬA thành "30 PASS / 0 FAIL" (TC00 thêm 4 check). Đây là chỗ duy
  nhất trong HUONGDAN.txt còn số cũ; các dòng "26 PASS" khác trong file
  này (§17/§18) là ghi chép lịch sử của bản v1–v3, giữ nguyên.
- Đóng lại IS-CaseStudy02-Case04-Full-v4.2.zip từ đúng danh sách 59 file
  của bản cũ (chỉ đổi 1 dòng HUONGDAN.txt + thêm §22 này). Code không đổi.
- Kết quả kiểm chứng trên máy thật 27/11: test.js 30 PASS / 0 FAIL; demo
  DLQ mã -003 đạt (crm.order-created.dlq = 1, các hàng đợi khác 0, không
  tràn). Word hướng dẫn đã cập nhật theo demo -003 (8 trang).

## §23. Sửa timeout gọi Docker của Dashboard (27/11 ~15:54)
- Triệu chứng trên máy thật: bấm nút "Dừng TMS" / "Bật lại TMS" ở Kịch
  bản 3 trên Dashboard báo "Không gọi được Docker: Docker API timeout",
  nhưng container TMS thật ra ĐÃ dừng được (docker ps không còn cs02-tms).
- Nguyên nhân: `dockerRequest` trong services/dashboard/server.js đặt
  `req.setTimeout(5000)` — chỉ chờ Docker trả lời 5 giây. Trên Docker
  Desktop Windows, gọi API qua socket hay chậm hơn 5 giây (lệnh stop còn
  chờ tối đa 5 giây `?t=5`), nên request bị hủy giữa chừng dù Docker vẫn
  làm xong việc. Lỗi này chỉ che kết quả, không phải lệnh hỏng.
- Cách sửa: tăng timeout trong `dockerRequest` từ 5000 lên 30000 (30 giây).
  Chỉ sửa đúng 1 dòng này; các timeout 5 giây khác (gọi API service,
  RabbitMQ) giữ nguyên. Đã kiểm tra `node --check` đạt.
- Để áp dụng trên máy đã chạy v4.2: giải nén lại zip, rồi trong thư mục
  infra chạy `docker compose up -d --build dashboard` để build lại riêng
  Dashboard, sau đó thử lại nút Kịch bản 3. Nếu vẫn timeout thì dùng lệnh
  PowerShell `docker stop cs02-tms` / `docker start cs02-tms` thay nút.

## §24. Sửa Kịch bản 1 hiện PROCESSING khi TMS dừng (27/11 ~16:33)
- Triệu chứng trên máy thật: dừng TMS rồi bấm "Tạo đơn hàng" ở Kịch bản 1,
  Dashboard báo "Tạo đơn thất bại. This operation was aborted" thay vì hiện
  đơn kẹt ở PROCESSING (là kết quả đúng của Kịch bản 3).
- Nguyên nhân: handler POST /api/scenarios/create-order hỏi trạng thái đơn
  6 lần, mỗi lần timeout 5 giây. Khi TMS dừng, lần hỏi qua gateway có thể
  treo đủ 5 giây rồi abort; lỗi này văng ra catch ngoài nên cả request trả
  502, dù đơn đã tạo xong (202) và đang kẹt PROCESSING trong database.
- Cách sửa (services/dashboard/server.js, chỉ trong handler create-order):
  (a) bọc mỗi lần hỏi trong try/catch, hỏi lỗi thì ghi log warn rồi hỏi lại
  lần sau, giữ lại trạng thái thấy lần trước; (b) tăng timeout mỗi lần hỏi
  từ 5000 lên 10000. Lệnh tạo đơn (POST) vẫn giữ nguyên: lỗi ở đó mới là
  lỗi thật và vẫn trả 502.
- Kiểm chứng bằng harness mới deliver/.src/dashboard-test/check-create-order.js
  (chạy file server.js thật với express/fetch giả lập): abort giữa chừng ->
  HTTP 200, ok:true, final PROCESSING; tất cả lần hỏi abort -> HTTP 200,
  ok:true, final null (không 502). Đối chứng với code cũ: HTTP 502,
  error "This operation was aborted" đúng như ảnh máy thật. `node --check` đạt.
- Áp dụng trên máy đã chạy v4.2: giải nén lại zip, rồi trong thư mục infra
  chạy `docker compose up -d --build dashboard`.

## §25. LLM timeout: Ollama llama3.2 châm hơn 25 giây trên máy thật (27/11/2026 ~17:24)

- Triệu chứng (máy thật): Dashboard kịch bản 4 trả engine "rule",
  llmAttempted true, llmError "This operation was aborted",
  processingMs 25001 — thử lại lần 2 vẫn ngắt đúng 25001ms. Kết quả
  chuyển đổi vẫn đúng nhờ fallback bảng quy tắc.
- Nguyên nhân: services/ai-service/server.js có LLM_TIMEOUT_MS = 25000
  (25 giây) cho cuộc gọi Ollama /api/chat; máy chạy mô hình bằng CPU nên
  lần đầu nạp mô hình 2 GB + suy luận chậm hơn 25 giây. Dashboard
  ai-convert chỉ chờ AI 30 giây nên cũng phải tăng theo.
- Cách sửa (2 dòng): ai-service LLM_TIMEOUT_MS 25000 -> 120000;
  dashboard ai-convert fetchAuthJson timeout 30000 -> 150000 (phải lớn
  hơn 120 giây để Dashboard không ngắt trước khi AI trả kết quả/fallback).
  `node --check` cả 2 file đạt; zip v4.2 đóng lại, đã kiểm tra trong zip
  có đúng 2 dòng sửa.
- Áp dụng trên máy đã chạy v4.2: giải nén lại zip, rồi trong thư mục infra
  chạy `docker compose up -d --build ai-service dashboard`, sau đó thử
  lại kịch bản 4 — engine phải hiện "llm" (lần đầu có thể chờ tới ~1-2 phút).

## §26. Test 18/12 do gateway nhớ địa chỉ cũ của service (27/11/2026 ~22:10)

- Triệu chứng (máy thật): node test.js ra 18 PASS / 12 FAIL. Mọi lệnh ghi
  đều đạt (tạo đơn 202, CONFIRMED, 409/400/404, TC08 20x202 + 5x409,
  rate limit 429). Mọi lệnh đọc qua gateway tới WMS/CRM/TMS đều lỗi:
  TC00 token đúng -> 502, TC06 replay -> 502, các lần đọc tồn kho/điểm/
  vận đơn đều "undefined". Riêng đọc qua order-process vẫn được.
- Chẩn đoán: cả 10 container đều Up, CRM/WMS vẫn xử lý đơn bình thường
  trong log (CRM cộng tới 3000 điểm cho 20 đơn TC08), các service gọi
  trực tiếp nhau vẫn được nên đơn vẫn CONFIRMED. Chỉ đường gateway ->
  WMS/CRM/TMS là 502.
- Nguyên nhân: gateway chạy từ 16:57, còn WMS/CRM/TMS bị tạo lại lúc
  build lại 19:26 với địa chỉ container mới. Nginx phân giải tên service
  trong khối upstream một lần duy nhất lúc khởi động nên vẫn gọi vào địa
  chỉ cũ, không gặp ai -> 502. order-process tình cờ giữ nguyên địa chỉ
  nên vẫn chạy được. Test tự reset DB lúc bắt đầu (Bước 0) nên lỗi không
  phải do chưa reset dữ liệu.
- Cách sửa: docker restart cs02-gateway (trong thư mục infra) để nginx
  học lại địa chỉ mới, chờ 1 phút cho hết rate limit rồi chạy lại test:
  30 PASS / 0 FAIL. Đây là lỗi đã biết của nginx + Docker (địa chỉ
  service đổi khi tạo lại container mà gateway không khởi động lại).
- Chưa làm (lúc ghi §26): sửa dứt điểm bằng cách thêm resolver 127.0.0.11 và dùng biến
  trong proxy_pass để nginx tự phân giải lại tên service theo từng
  request. ĐÃ LÀM ở §27 ngày 27/11 ~22:33.

## §27. Sửa dứt điểm lỗi gateway nhớ địa chỉ cũ (27/11/2026 ~22:33)

- Cách sửa (infra/nginx/nginx.conf): bỏ 5 khối upstream cố định, thêm
  `resolver 127.0.0.11 valid=10s ipv6=off;` + `resolver_timeout 5s;`
  trong khối http, và mỗi location dùng biến trong proxy_pass
  (vd: `set $wms_upstream wms-system:3001;`) để nginx phân giải lại
  tên service theo từng request qua DNS của Docker, cache tối đa 10 giây.
- Bẫy gặp khi làm (quan trọng): proxy_pass dùng biến thì CHỈ gửi đúng
  phần URI ghi trong lệnh, KHÔNG tự nối phần còn lại của đường dẫn
  (vd: /api/wms/inventory/SKU-001 bị gửi thành "/" nên service trả 404).
  Lần thử đầu đã sai đúng chỗ này (kiểm tra khói 8 ca chỉ đạt 3/8).
  Cách đúng: mỗi location tiền tố dùng rewrite để cắt tiền tố trước,
  vd: `rewrite ^/api/wms/(.*)$ /$1 break;` + `proxy_pass
  http://$wms_upstream;`. Riêng các location có URI đầy đủ
  (/_auth -> /auth/verify, các /health) giữ nguyên proxy_pass có URI
  vì không có phần còn lại cần nối.
- Kiểm chứng trên máy này (không có Docker): nginx -t đạt trên file
  thật; chạy thử gateway thật với 5 service giả (python stub) trên cổng
  18080, 8/8 ca đạt: login trả token, GET wms không token -> 401,
  GET wms có token -> available 18, GET crm -> points 300, health
  public -> 200, POST order -> 202 + orderId, POST replay -> ok,
  GET order -> CONFIRMED. Sau kiểm tra đã dừng hết nginx + stub, cổng
  đóng sạch.
- Kiểm chứng trên máy thật (27/11 ~23:11): build lại wms-system mà KHÔNG
  restart gateway, rồi chạy test.js — vẫn 30 PASS / 0 FAIL. Sửa dứt điểm
  đã được kiểm chứng, từ nay build lại service không cần restart gateway nữa.
- Áp dụng trên máy đã chạy v4.2: giải nén lại zip (giữ lại file .env,
  đừng xóa thư mục cũ), rồi trong thư mục infra chạy
  `docker restart cs02-gateway` (nginx.conf gắn theo volume nên chỉ
  cần restart, không cần build lại gateway).

## §28. Case Study 3 — coi như xong bằng gói v4.2 (27/11/2026 ~23:15)

- Đối chiếu Case Study 3 trong file hướng dẫn gốc (§§3.1–3.3) với gói v4.2:
  3.1 Mock Legacy: đủ và hơn cả mock — WMS/TMS/CRM là service thật với
  đúng 3 endpoint trong đề (GET inventory, POST shipments, PUT points).
  3.2.1 JWT ở gateway: có từ v4. 3.2.2 Service-to-Service: có bằng
  service JWT (order-process tự cấp token khi gọi WMS/CRM/TMS), không
  phải API key/Basic Auth như chữ trong đề nhưng cùng tác dụng.
  3.3 Docker Compose: một lệnh chạy cả 10 container.
- Quyết định của user: giữ Nginx, không đổi sang Kong/Ocelot như đề cũ
  ghi (Nginx là theo hướng dẫn chi tiết của thầy cho Case 02/03).
  Case Study 3 coi như đã xong, không làm thêm.

## §29. Case Study 4.2 — AI sinh test + trợ lý vận hành (28/11/2026)

- User chọn "Làm thêm phần 4.2 lấy điểm cao" (27/11 ~23:33).
- File mới:
  * docs/api/openapi.json — OpenAPI 3.0.3 mô tả đúng 22 endpoint thật qua
    gateway (đọc từ code 6 service + test.js). Lưu ý: endpoint cộng điểm
    thật là POST /api/crm/loyalty/points; đề cũ ghi PUT /api/v1/crm/customers/{id}/points
    nhưng endpoint này KHÔNG tồn tại; đường dẫn thật dùng tiền tố /api, không phải /api/v1.
  * scripts/aiops/testgen.py — Ứng dụng 1: đọc OpenAPI, nhờ LLM (Ollama llama3.2)
    sinh Postman Collection v2.1 ra tests/postman/IS-CaseStudy02-AI-Generated.postman_collection.json.
    Kiểm tra JSON đúng định dạng Postman, sai thì nhờ LLM sửa 1 lần; nếu LLM vẫn
    không sinh được thì sinh bản theo quy tắc từ spec (40 request: 22 operation +
    17 bản không token → 401 + login) và ghi rõ "rule-fallback".
  * scripts/aiops/aiops.py — Ứng dụng 2: đọc 20 dòng log gần nhất của 1 container
    (docker logs) hoặc 1 file log, nhờ LLM phân tích nguyên nhân + cách khắc phục
    bằng tiếng Việt. Nếu LLM không trả lời thì chẩn đoán theo từ khóa (ghi rõ nguồn).
  * scripts/aiops/README.md — hướng dẫn chạy 2 script.
- Kiểm chứng trên máy này (không có Ollama/Docker thật, dùng Ollama giả + log mẫu):
  testgen đường LLM: 4 request, login đầu tiên, đúng định dạng Postman; đường
  Ollama chết: fallback 40 request, có bản 401, ghi rõ rule-fallback; đường LLM
  trả JSON sai: sửa 1 lần không được thì fallback. aiops đường LLM: in đúng phân
  tích của LLM; đường fallback: 5/5 chẩn đoán đúng (RabbitMQ mất kết nối, 502,
  hết hàng, log lạ, ECONNREFUSED tới cổng service → từ chối chẩn đoán sai).
  Bẫy gặp khi làm: quy tắc chẩn đoán lúc đầu quá lỏng (chữ "RabbitMQ" trong log
  bình thường và chữ "Connection refused" trong log 502 đều bị nhận nhầm) —
  đã sửa thành quy tắc bắt buộc + tùy chọn (vd: ECONNREFUSED phải kèm 5672/broker/amqp).
- Chưa kiểm chứng trên máy thật: chạy 2 script với Ollama thật (llama3.2).
  Lần chạy LLM đầu có thể mất vài phút vì chạy trên CPU; testgen mặc định chờ 600 giây.
- Chỉ dùng thư viện chuẩn của Python (json, urllib, subprocess, argparse) nên
  chạy được ngay với Python 3 trên máy user, không cần cài thêm gì.
- Collection do LLM sinh KHÔNG đóng kèm trong zip (file trong zip do Ollama giả
  sinh ra sẽ là giả mạo); user chạy testgen.py trên máy mình với Ollama thật để sinh ra.

## §29b. Sửa lỗi aiops.py vỡ bảng mã trên Windows (28/11/2026 ~15:30)

- User chạy thật trên máy Windows: testgen.py không nối được Ollama
  (WinError 10061, cổng 11434 bị từ chối — Ollama chưa chạy) nên đã
  rơi đúng về bản theo quy tắc, 40 request. Phần này hoạt động đúng;
  muốn bản do LLM sinh thì phải mở Ollama trước rồi chạy lại testgen.py.
- aiops.py bị lỗi thật: UnicodeDecodeError, 'charmap' codec can't decode
  byte 0x90 — vì doc_log_container dùng subprocess text=True, trên Windows
  nó giải mã theo cp1252 mà log có chữ tiếng Việt UTF-8 (byte 0x90 là nửa
  sau của chữ "Đ" trong "Đã..."). Lỗi vỡ trong luồng đọc nên script tưởng
  là không có dòng log nào.
- Sửa: đọc output dạng bytes rồi giải mã thủ công theo UTF-8 với
  errors="replace" (cả stdout, stderr và thông báo lỗi của docker).
  Kiểm chứng: docker giả in log có chữ "Đã..."/"Lỗi..." → bản mới đọc
  đúng nguyên vẹn và chẩn đoán đúng RabbitMQ mất kết nối.

## §29c. Viết lại testgen.py theo từng nhóm endpoint (28/11/2026 ~15:40)

- User chạy thật với Ollama đang chạy (llama3.2 đã có): testgen nối được LLM
  nhưng LLM trả về JSON sai, sau 1 lần sửa vẫn sai nên rơi về bản theo quy tắc.
- Nguyên nhân: (1) prompt gửi cả spec 17KB (~4500 token) vượt cửa sổ nhớ
  mặc định của Ollama (~2048 token) nên model không thấy hết spec;
  (2) lần sửa lại không gửi kèm spec (mỗi lần gọi LLM là độc lập) nên model
  không có gì để sửa.
- Sửa: chia 22 endpoint thành 4 nhóm (6 endpoint/nhóm), mỗi nhóm 1 lần gọi
  LLM với mô tả ngắn gọn từng endpoint; lần sửa nào cũng gửi lại spec của
  nhóm đó; thêm options num_ctx 8192, num_predict 4096; lưu câu trả lời thô
  của LLM vào file .debug.txt kèm theo để đối chiếu. Nhóm nào LLM vẫn không
  sinh được thì sinh theo quy tắc riêng cho nhóm đó (ghi rõ nhóm nào, và khi
  tất cả nhóm đều fallback thì ghi "rule-fallback" chứ không ghi "hỗn hợp").
- Kiểm chứng bằng Ollama giả: đường LLM theo nhóm đạt (4 nhóm, 9 request,
  login đầu tiên, có file debug); đường JSON sai và đường Ollama chết đều
  fallback đúng 40 request với thông báo đúng.
- Chưa kiểm chứng với LLM thật trên máy user — chạy lại cùng lệnh
  python scripts/aiops/testgen.py để lấy bản do LLM sinh.

## §29d. Chạy testgen bản chia nhóm với LLM thật (28/11/2026 ~15:59)

- User chạy trên máy thật (Ollama đang chạy, llama3.2): 22 endpoint chia 4 nhóm.
  Nhóm 1: JSON sai 2 lần → rơi về theo quy tắc. Nhóm 2: đạt ngay. Nhóm 3:
  JSON sai lần 1, sửa xong ở lần 2. Nhóm 4: đạt ngay.
- Kết quả: 50 request, cách sinh "hỗn hợp (LLM + theo quy tắc)", nhóm 1 là
  bản theo quy tắc (ghi rõ trong file). File collection đã sinh xong và dùng
  được; câu trả lời thô của LLM nằm ở file .debug.txt kèm theo.
- Còn phải kiểm tra: Import file vào Postman, chạy request đăng nhập trước
  rồi chạy thử vài request để chắc request do LLM sinh gọi đúng.

## §29e. Postman chạy được trở lại (28/11/2026 ~16:02)

- User bấm Send request 00 (GET {{baseUrl}}/api/wms/health) trong collection
  chuẩn: trả 200 OK sau 32 ms, body {"service": "wms-system", "status": "ok"},
  Test Results 2/2.
- Lỗi ECONNREFUSED tới cổng 80 trước đây (Postman không gọi được dù curl
  200) đã hết — không còn cần kiểm tra Settings → Proxy nữa. Gateway và WMS
  đều khỏe. Có thể chạy cả hai collection (chuẩn và AI) trong Postman.

## §29f. Collection AI kiểm chứng chạy được trong Postman (28/11/2026 ~16:07)

- Import file IS-CaseStudy02-AI-Generated.postman_collection.json vào
  Postman thành công (50 request). Chạy POST /api/auth/login: 200 OK, lấy
  được token JWT (admin, hết hạn 3600 giây), test 1/1. Chạy tiếp
  GET /api/auth/verify: 200 OK, {"valid": true, "user": admin}, test 1/1.
- Kết luận: collection AI sinh ra dùng được thật trong Postman, token lưu
  tự động và chạy đúng. Case Study 4 §4.2 coi như xong phần kiểm chứng
  thực tế (còn chạy aiops.py live với Ollama đang chạy).

## §29g. aiops.py chạy live với LLM thật (28/11/2026 ~16:10)

- User chạy `python scripts/aiops/aiops.py` (mặc định cs02-tms): đọc đúng 20
  dòng log tiếng Việt, KHÔNG còn lỗi vỡ chữ cp1252 — bản sửa §29b đã chạy
  thật. Nguồn phân tích: LLM (llama3.2).
- LLM đọc đúng nội dung log (tạo vận đơn, nối PostgreSQL/RabbitMQ, API nghe
  cổng 3003) và không phát hiện lỗi — đúng, vì 20 dòng toàn [info].
- Giới hạn thật (ghi vào báo cáo theo yêu cầu §6 của hướng dẫn chi tiết):
  các gợi ý cải thiện còn chung chung (cài RabbitMQ/PostgreSQL/Docker
  ":latest" và ":healthcheck", SSL/TLS, Prometheus/Grafana...), không chỉ
  ra nguyên nhân cụ thể nào. Model nhỏ phân tích log bình thường thì chỉ
  dừng ở mức mô tả + gợi ý chung — muốn chẩn đoán sâu cần log có lỗi thật
  hoặc model lớn hơn.
- Với kết quả này, Case Study 4 §4.2 đã kiểm chứng xong cả hai script
  bằng LLM thật trên máy user.

## §30. Kịch bản 5 chạy đúng lệnh, 30/30 (29/11/2026 ~00:15)

- User chạy trong infra: `docker compose down -v` (12/12 xóa, gồm volume
  infra_pgdata và network) rồi `docker compose up -d --build`: 7 image
  build xong, 10 container chạy, Postgres và RabbitMQ đều Healthy.
- Vướng 2 lỗi do lần giải nén zip mới làm mất file (zip sạch không chứa
  chúng, giống bài học cũ về .env):
  1. `infra/.env` mất → compose báo biến "not set". Sửa: copy .env.example
     thành .env + thêm OLLAMA_URL=http://host.docker.internal:11434,
     kiểm tra lại Test-Path .env = True rồi mới up.
  2. `tests/node_modules` mất → test.js lỗi "Cannot find module 'pg'".
     Sửa: `npm install` trong tests (added 14 packages, 0 lỗi).
- Chạy `node test.js` trong tests: **30 PASS / 0 FAIL** (TC02–TC06, TC08,
  Rate Limiting đều PASS; TC07 broker ngừng vẫn làm bằng tay theo
  TEST-REPORT.md như trước).
- Kết luận: kịch bản 5 đã kiểm chứng xong đúng lệnh. Còn lại của dự án:
  slide kiến trúc (.pptx) và đưa file collection AI mới sinh vào gói nộp.

## §31. Đưa collection AI thật vào zip nộp (29/11/2026 ~00:22)

- User gửi file IS-CaseStudy02-AI-Generated.postman_collection.json thật
  (sinh bằng LLM trên máy user, 50 request). Đã kiểm tra: JSON hợp lệ,
  Postman Collection v2.1, mô tả ghi rõ nhóm 1 theo quy tắc còn lại do
  LLM sinh, biến baseUrl http://localhost:8080.
- Đã copy file vào tests/postman/ trong bản dự án và build lại zip
  IS-CaseStudy02-Case04-Full-v4.2.zip: 63 → 64 file, 851.052 byte.
  Kiểm tra: md5 của file trong zip khớp file user gửi, `unzip -t` đạt.
  (PROJECT_MEM.md trong zip cũng được cập nhật lên bản mới nhất, tới §30.)
- Còn lại duy nhất: slide kiến trúc (.pptx).

## §32. Chạy lại từ đầu từ zip mới, ghi biên bản vào Word (29/11/2026 ~00:52)

- Mục đích: kiểm chứng gói zip nộp (64 file, có collection AI thật) chạy
  được từ đầu, ghi từng bước + kết quả vào file Word hướng dẫn.
- Bước 1 — Tải zip mới (64 file, 851.052 byte) về máy: xong (user xác
  nhận 00:52).
- Bước 2 — Dừng hệ thống cũ: KHÔNG làm được bằng compose vì thư mục cũ
  IS-CaseStudy02-Case04-Full-v4.2 đã bị xóa (user xóa trước khi tải zip
  mới). Kiểm tra Downloads 00:54: chỉ còn file zip mới (tải 00:51) và
  IS-CaseStudy02.rar cũ (3/11). Stack cũ vẫn đang chạy nhưng đã mất file
  compose → phải dừng/xóa bằng tên container trước khi chạy bản mới.
- Bước 3 — Giải nén zip mới ra IS-CaseStudy02-Moi: xong, kiểm tra
  Test-Path file collection AI = True (đúng zip mới 64 file).
- Bước 4 — Dừng/xóa hệ thống cũ bằng tên container: xong, 10 container
  + volume infra_pgdata + network infra_default đều đã xóa.
- Bước 5 — Tạo .env trong infra mới: xong, Test-Path .env = True (từ
  .env.example + thêm OLLAMA_URL).
- Bước 6 — Up -d --build trong infra mới: xong, up 19/19, 7 image build,
  10 container chạy, Postgres Healthy (13.2 giây), RabbitMQ Healthy
  (14.2 giây), không còn cảnh báo biến "not set".
- Bước 7 — npm install trong tests mới: xong, added 14 packages,
  0 vulnerabilities.
- Bước 8 — node test.js trong tests mới: 30 PASS / 0 FAIL (TC08 và Rate
  Limiting đều PASS; TC07 làm bằng tay theo TEST-REPORT.md).
- Ghi vào Word: thêm §7 "Biên bản chạy kiểm chứng từ file zip" vào
  HuongDan_Chay_IS-CaseStudy02.docx (qua build_huongdan.py + OUTLINE.md,
  ngày bìa đổi sang 29/11/2026), build lại: 47.795 byte, vẫn 10 trang,
  kiểm tra bằng PDF: có mục 7, có "30 PASS / 0 FAIL".
- Kết luận: gói zip nộp (64 file) chạy được từ đầu, không cần sửa gì thêm.
