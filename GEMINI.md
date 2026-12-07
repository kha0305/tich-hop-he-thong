# Quy tắc dự án — Tích Hợp Hệ Thống

## 1. Kế thừa luật toàn cục
- Tuân thủ đầy đủ Luật 1 đến Luật 39 trong `C:\Users\ASUS\.gemini\GEMINI.md`.
- Không dùng emoji trong code, giao diện, log, tài liệu và tin nhắn.
- Viết tiếng Việt có dấu đầy đủ, đúng chính tả.

## 2. Thủ tục bắt đầu và kết thúc phiên
- Trước khi sửa code hoặc chạy lệnh, phải đọc đủ 3 file gốc: `GEMINI.md`, `NHAT_KY_HOAT_DONG.md`, `SO_TAY_KIEM_TRA_BUG.md`.
- Trước khi bắt đầu làm bất kỳ công việc nào (phân tích, thiết kế, lập đặc tả, viết/sửa code, kiểm thử), bắt buộc chạy `python scripts/convert_docs.py` nếu `docs/nguon/` có thay đổi (bao gồm `docs/nguon/huong-dan-them.txt`), rồi đọc đầy đủ tài liệu hướng dẫn ở dạng Markdown tại `docs/md/` (trong đó có `docs/md/huong-dan-them.md`). Tuyệt đối không đọc trực tiếp file gốc dạng khác khi chưa chuyển sang `.md`.
- Câu đầu tiên trong câu trả lời phải ghi rõ:
  `Xác nhận: Đã đọc và tuân thủ các quy tắc dự án tại D:\Do-an\Tich Hop He Thong\GEMINI.md`
- Cập nhật `NHAT_KY_HOAT_DONG.md` dần theo từng bước hoàn thành (không đợi xong hết mới ghi).
- Mọi lỗi đã sửa và kiểm thử đạt phải ghi đủ 4 mục vào `SO_TAY_KIEM_TRA_BUG.md` và đối chiếu lại trước khi báo xong.

## 3. Quy trình phân tích, code và kiểm thử
- Phân tích trước, nêu rõ file sẽ sửa và kết quả dự kiến, chờ người dùng duyệt rồi mới sửa.
- Tính năng mới hoặc thay đổi lớn làm theo quy trình 7 bước `spec-ponytail` (đặc tả tại `specs/<slug>/spec.md`, hỏi làm rõ, lập kế hoạch chờ duyệt, chia việc nhỏ, code gọn theo thang Ponytail, nghiệm thu).
- Trước khi viết hoặc sửa code, đọc skill `code-bug-short` (`C:\Users\ASUS\.gemini\config\skills\code-bug-short\SKILL.md`).
- Sửa lỗi theo 4 bước: ghi rõ dòng triệu chứng, tái hiện bằng test thật, nêu nguyên nhân gốc, sửa nhỏ nhất và chạy lại test.
- Chỉ báo xong khi đã chạy kiểm tra thật (biên dịch, unit/integration test, kiểm tra giao diện nếu có) và rà đủ 16 họ bug.

## 4. Thông tin kỹ thuật dự án (đã chốt cho Case Study 02-04)
- API Gateway: Kong Gateway Open Source (chế độ DB-less declarative `kong.yml`, plugin JWT + Rate Limiting).
- Message Broker: RabbitMQ (`rabbitmq:3-management`, Topic Exchange, Retry + Dead Letter Queue).
- Ngôn ngữ / Framework: Python 3.11+ (FastAPI) cho Integration Services, Mock Legacy Systems và AI Scripts; HTML + TailwindCSS + Chart.js cho CEO Monitoring Dashboard.
- Cơ sở dữ liệu: PostgreSQL 15+ (1 container PostgreSQL chia 4 database logic độc lập: `order_db`, `wms_db`, `crm_db`, `tms_db` theo mô hình Database per Service, không truy vấn chéo DB).
- AI / LLM: Gemini API (Free Tier) kèm chế độ fallback nội bộ khi chưa có API key.
- Cấu trúc thư mục: `src/`, `tests/`, `docs/` (`docs/nguon/`, `docs/md/`, `docs/architecture/`, `docs/api/`), `specs/`, `postman/`, `scripts/`, `.env.example` (không chứa bí mật thật).
- Lệnh kiểm tra hiện có: đồng bộ tài liệu `python scripts/convert_docs.py`, chạy test chuyển tài liệu `python -m unittest -v tests/test_convert_docs.py`, kiểm tra Docker `docker compose config`.

## 5. Quy chuẩn tích hợp hệ thống và hợp đồng API
- Mọi API và luồng tích hợp giữa các hệ thống phải có tài liệu hợp đồng trong `docs/` (endpoint, request/response, mã lỗi chuẩn) trước hoặc song song với lúc viết code.
- Chuẩn hóa cấu trúc phản hồi lỗi thống nhất giữa các service (gồm tối thiểu `error_code`, `message`, `timestamp`, `trace_id`).
- Mọi lời gọi ra hệ thống ngoài hoặc giữa các service (HTTP/REST, Webhook, Message Queue) bắt buộc có `timeout` rõ ràng, cơ chế retry có giới hạn và giãn cách (tránh lặp vô hạn), và thiết kế `idempotent` cho thao tác ghi/đồng bộ để tránh trùng dữ liệu khi thử lại.
- Mọi kết nối liên hệ thống và webhook phải xác thực hợp lệ (JWT, API key hoặc chữ ký payload qua biến môi trường), không tin dữ liệu thô từ bên ngoài.
- Dữ liệu thời gian trao đổi giữa các hệ thống luôn dùng chuẩn UTC ISO 8601 (`Z`); tiền tệ dùng số nguyên hoặc kiểu thập phân chính xác, không dùng `float`.
- Log phải gắn `correlation_id` / `request_id` xuyên suốt các service để truy vết lỗi liên hệ thống.

## 6. Quy chuẩn Docker và biến môi trường
- Mỗi service trong `src/<ten-service>/` phải có `Dockerfile` riêng (ưu tiên image gọn nhẹ, multi-stage build khi cần) và không đóng gói file bí mật hay dữ liệu tạm vào image.
- Mọi service API và database trong `docker-compose.yml` phải khai báo `healthcheck` thật, dùng `depends_on` với `condition: service_healthy`, và gọi nhau qua tên service nội bộ trong mạng `integration-net` (không hard-code IP hay `localhost` giữa các container).
- Khi thêm hoặc đổi biến môi trường, bắt buộc cập nhật đồng bộ giá trị mẫu vào `.env.example` (tuyệt đối không ghi mật khẩu hay khóa thật).
- Sau mỗi lần sửa `Dockerfile` hoặc `docker-compose.yml`, bắt buộc chạy `docker compose config`; khi đã có service thật, phải chạy `docker compose up -d --build` và kiểm tra trạng thái container `healthy` trước khi báo xong.

## 7. Quy chuẩn Postman và kiểm thử đầu cuối
- Mỗi khi thêm mới hoặc chỉnh sửa endpoint API, bắt buộc cập nhật tương ứng vào `postman/integration-project.postman_collection.json` kèm dữ liệu mẫu và script `pm.test` kiểm tra mã trạng thái, thời gian phản hồi và cấu trúc JSON.
- Không lưu URL cố định hay token/mật khẩu thật trong Collection; luôn dùng biến môi trường (`{{base_url}}`, `{{access_token}}`, ...) trong `postman/*.postman_environment.json`.
- Các kịch bản tích hợp nhiều bước phải được sắp xếp theo thứ tự chạy được bằng Postman Collection Runner (từ đăng nhập -> gọi service nguồn -> kiểm tra kết quả đồng bộ ở service đích).

## 8. Quy chuẩn tiếp nhận và đọc tài liệu môn học
- Tài liệu gốc do người dùng cung cấp (`.docx`, `.pptx`, `.pdf`, `.html`, `.txt`, `.csv`, ảnh...) đặt tại `docs/nguon/`.
- Hướng dẫn bổ sung do người dùng dán thêm được lưu theo từng mục phân tách rõ tại `docs/nguon/huong-dan-them.txt`.
- **Quy tắc bắt buộc về định dạng đọc tài liệu:** Mọi tài liệu đề bài, case study và hướng dẫn phải được chuyển sang Markdown tại `docs/md/` bằng `python scripts/convert_docs.py` trước khi đọc. Bắt buộc chỉ đọc và làm việc trên các file `.md` trong `docs/md/`. Tuyệt đối không đọc trực tiếp các file dạng khác (`.docx`, `.pptx`, `.pdf`, `.html`, `.txt`, `.csv`, ...) khi chưa chuyển sang `.md`.
- Nếu `convert_docs.py` chưa chuyển được một file `.pdf` (hoặc gặp ảnh chụp `.png`, `.jpg`, ...), phải xử lý chuyển/tóm tắt nội dung sang file `.md` trong `docs/md/` trước rồi mới sử dụng bản `.md` đó làm căn cứ phân tích, thiết kế và lập trình.
- Trước khi thực hiện bất kỳ bước phân tích, thiết kế, lập kế hoạch hay triển khai code nào, bắt buộc kiểm tra đồng bộ bằng `python scripts/convert_docs.py` và đọc kỹ `docs/md/huong-dan-them.md` cùng các file `.md` liên quan trong `docs/md/`.
