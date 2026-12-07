<!-- Nguồn trong zip: docs/test-report/TEST-REPORT.md -->

# Báo cáo kiểm thử — Case Study 02

## 1. Phạm vi
Kiểm thử luồng tạo đơn hàng xuyên suốt Gateway → Order Process → WMS/CRM/TMS
qua RabbitMQ, theo bộ TC00–TC08 trong hướng dẫn (TC00 là kiểm tra JWT,
thêm ở bản v4).

## 2. Cách chạy kiểm thử tự động
```powershell
cd infra
copy .env.example .env
docker compose up -d --build
docker compose ps   # chờ postgres/rabbitmq Healthy, các API Started
cd ..\tests
npm install
node test.js
```
Dữ liệu mẫu: `SKU-001` tồn 20 giá 150.000đ, `SKU-002` tồn 5 giá 80.000đ,
khách `CUS-001` 0 điểm. `test.js` tự reset dữ liệu trước khi chạy.

## 3. Bảng kết quả (Bảng 07)

| Test Case ID | Dữ liệu / điều kiện | Kết quả mong đợi | Kết quả thực tế | Pass/Fail | Bằng chứng / ghi chú |
|---|---|---|---|---|---|
| TC00 | Gọi API không kèm token; token sai; đăng nhập sai mật khẩu; đăng nhập đúng | Không token → 401; token sai → 401; sai mật khẩu → 401; token đúng → 200 | Gateway trả 401 cho 3 trường hợp đầu; đăng nhập đúng trả token, gọi kèm token trả 200 | PASS | Kiểm thử tự động (test.js, 4 check) |
| TC01 | SKU-001 còn đủ hàng; request hợp lệ | 202 Accepted; tạo orderId; event được phát; 3 consumer xử lý | Trả về 202 Accepted; orderId dạng ORD-...; đơn đổi sang CONFIRMED; tồn kho trừ 20→18; điểm tích +300; vận đơn PENDING_PICKUP | PASS | Đạt chuẩn cả kiểm thử tự động (test.js), Newman CLI và Postman Desktop |
| TC02 | Số lượng 999 > tồn kho | 409 Conflict; không phát order.created; CRM/TMS không đổi | Trả về 409 Conflict với mã lỗi INSUFFICIENT_STOCK; tồn kho giữ nguyên 18; CRM/TMS không đổi | PASS | Đạt chuẩn kiểm thử tự động và Postman Desktop |
| TC03 | Thiếu customerId / items rỗng | 400 Bad Request; không ghi nhận đơn | Cả 2 request đều trả về 400 Bad Request; không tạo đơn trong order_db | PASS | Đạt chuẩn kiểm thử tự động và Postman Desktop |
| TC04 | SKU không tồn tại | 404; không phát event | Trả về 404 Not Found với mã SKU_NOT_FOUND; không phát sự kiện | PASS | Đạt chuẩn kiểm thử tự động và Postman Desktop |
| TC05 | CRM consumer tạm dừng | Đơn vẫn được tiếp nhận; message CRM nằm lại queue; chạy lại consumer thì xử lý tiếp, không cộng điểm 2 lần | Đơn nhận 202 Accepted; tin nhắn nằm chờ trong queue crm.order-created (Ready=1); bật lại consumer thì cộng điểm bù thành 380 và đơn đổi sang CONFIRMED | PASS | Đạt chuẩn kiểm thử tự động, Newman CLI và giao diện RabbitMQ Management |
| TC06 | Phát lại eventId đã xử lý | Không trừ kho/cộng điểm/tạo vận đơn lần 2 | Replay sự kiện trả về 200 OK; điểm giữ nguyên 380; tồn kho SKU-002 giữ nguyên 4 (chống xử lý trùng lặp thành công) | PASS | Đạt chuẩn kiểm thử tự động và Postman Desktop |
| TC07 | RabbitMQ không kết nối được | API không báo thành công giả (503), tự nhả hàng đã giữ, có log | Trả về 503 BROKER_UNAVAILABLE; đơn đánh dấu FAILED; hàng giữ trong WMS chuyển RELEASED; kho bảo toàn 18; bật lại broker hệ thống tự phục hồi nhận đơn bình thường | PASS | Đã thực nghiệm thủ công thành công; đối soát log container và dữ liệu PostgreSQL |
| TC08 | 25 đơn đồng thời, tồn kho 20 | Đúng 20 đơn 202, 5 đơn 409; tồn kho về 0, không âm | Đúng 20 đơn nhận 202 Accepted, 5 đơn nhận 409 Conflict; tồn kho về đúng 0 và không bị âm; không đơn nào bị 429 | PASS | Đạt chuẩn kiểm thử đồng thời (test.js và Newman CLI) |

Thêm: Kiểm tra Rate Limiting tại Gateway (burst 150 request trong 1 phút): Hệ thống trả về HTTP 429 Too Many Requests khi vượt quá 100 req/phút theo đúng cấu hình Nginx limit_req. Kết quả: PASS.

## 4. Quy trình làm tay TC07
1. Tạo đơn hợp lệ để chắc hệ thống đang chạy tốt (202).
2. Dừng broker: `docker compose stop rabbitmq` (thư mục infra).
3. Tạo đơn hợp lệ khác → mong đợi: **503** `{error: BROKER_UNAVAILABLE}`,
   log order-process ghi "Không publish được sự kiện", tồn kho SKU giữ nguyên
   (hàng đã giữ được nhả), không có đơn PROCESSING mới trong `order_db`.
4. Chạy lại broker: `docker compose start rabbitmq`, chờ Healthy.
5. Tạo đơn lại → 202 bình thường.
6. Chụp log + response làm bằng chứng, điền vào bảng trên.

## 5. Quy trình làm tay TC05 trên RabbitMQ Management (tùy chọn)
Thay cho endpoint `/test/*`: vào http://localhost:15672 → Queues →
`crm.order-created`: dừng container `cs02-crm` (`docker compose stop crm-system`),
tạo đơn, quan sát message nằm lại queue; chạy lại container, quan sát điểm
chỉ cộng 1 lần.

## 6. Lỗi phát hiện và cách xử lý
1. Lỗi Docker Build (docker-credential-desktop not found):
   - Hiện tượng: Khi chạy `docker compose up -d --build`, BuildKit báo lỗi `error getting credentials - err: exec: "docker-credential-desktop": executable file not found in %PATH%`.
   - Nguyên nhân: Tệp cấu hình Docker CLI `%USERPROFILE%\.docker\config.json` chỉ định `credsStore: "desktop"`, trong khi tiến trình nền không tìm thấy executable này trên PATH.
   - Cách sửa: Xóa trường `"credsStore": "desktop"` trong `%USERPROFILE%\.docker\config.json`. Docker tải trực tiếp base image từ Docker Hub thành công.

2. Lỗi 409 INSUFFICIENT_STOCK khi gửi TC01 trên Postman:
   - Hiện tượng: Bấm Send request `TC01 - Tao don thanh cong` bị trả về mã lỗi HTTP 409 `INSUFFICIENT_STOCK`.
   - Nguyên nhân: Trước đó đợt kiểm thử TC08 đã mua hết sạch 20 sản phẩm `SKU-001` khiến tồn kho về 0.
   - Cách sửa: Tạo tệp tiện ích `reset-db.ps1` để đưa dữ liệu 4 database (`wms_db`, `crm_db`, `tms_db`, `order_db`) về trạng thái ban đầu (`SKU-001` = 20, `SKU-002` = 5, `CUS-001` = 0) chỉ trong 1 giây mà không cần tắt container.

3. Lỗi 502 Bad Gateway sau khi restart các container ở kịch bản TC07:
   - Hiện tượng: Sau khi khởi động lại backend ở bước phục hồi TC07, gửi request Health Check qua Nginx Gateway bị lỗi `502 Bad Gateway`.
   - Nguyên nhân: Nginx cache địa chỉ IP nội bộ cũ của container từ trước khi restart, dẫn đến lỗi `Connection refused` khi kết nối upstream.
   - Cách sửa: Khởi động lại container Gateway bằng lệnh `docker restart cs02-gateway` (hoặc `docker compose exec api-gateway nginx -s reload`) để Nginx cập nhật lại bản đồ DNS nội bộ.
