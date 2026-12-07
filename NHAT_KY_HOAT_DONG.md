# Nhật ký hoạt động — Tích Hợp Hệ Thống

## Trạng thái hiện tại (Bàn giao phiên)
- Đang dừng ở: Đã chuyển đổi toàn bộ tài liệu trong `docs/nguon/` sang `docs/md/`, tạo file hướng dẫn phân tách từng khối tại `docs/nguon/huong-dan-them.txt`, và bổ sung vào `GEMINI.md` (mục 2 và mục 8) luật bắt buộc chỉ đọc tài liệu ở dạng `.md` trong `docs/md/` (tuyệt đối không đọc file dạng khác khi chưa chuyển sang `.md`).
- File đã xong: `GEMINI.md`, `NHAT_KY_HOAT_DONG.md`, `SO_TAY_KIEM_TRA_BUG.md`, `.gitignore`, `.env.example`, `.dockerignore`, `docker-compose.yml`, `README.md`, bộ `postman/*.json`, `scripts/convert_docs.py`, `tests/test_convert_docs.py`, `docs/nguon/huong-dan-them.txt`, và các bản `.md` trong `docs/md/`.
- File đang dở: Không có.
- Lỗi đang dở: Không có.
- Bước tiếp theo: Người dùng mở phiên mới để nạp `GEMINI.md` vừa cập nhật, sau đó chốt 5 điểm kỹ thuật (API Gateway, ngôn ngữ Microservices/Dashboard, bố trí PostgreSQL, nhà cung cấp LLM, định dạng bàn giao) rồi bắt đầu lập đặc tả Case Study 02.

## Lịch sử hoạt động

### 2026-12-07 08:02 (+07:00) — Siết chặt luật bắt buộc chỉ đọc tài liệu dạng Markdown (.md)
- Việc đã làm: Cập nhật mục 2 và mục 8 trong `GEMINI.md` quy định bắt buộc chuyển mọi tài liệu sang `.md` tại `docs/md/` trước khi đọc và nghiêm cấm đọc trực tiếp tài liệu định dạng khác khi chưa chuyển sang `.md`.
- File thay đổi: `GEMINI.md`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: Đã đọc lại toàn bộ `GEMINI.md` xác nhận đúng nội dung và định dạng UTF-8.
- Còn lại: Chờ người dùng mở phiên mới để nạp `GEMINI.md` mới và chốt 5 điểm kỹ thuật cho Case Study 02–04.

### 2026-12-07 08:00 (+07:00) — Tiếp nhận tài liệu Case Study, tạo file hướng dẫn phân khối và bổ sung luật đọc hướng dẫn
- Việc đã làm: Chuyển 5 file `.docx` từ `docs/nguon/` sang `docs/md/`; tạo `docs/nguon/huong-dan-them.txt` với khung phân cách `[HƯỚNG DẪN XX]` rõ ràng và điền `[HƯỚNG DẪN 01]` (yêu cầu & sản phẩm Case Study 02, 03, 04); bổ sung quy tắc bắt buộc đọc `docs/nguon/huong-dan-them.txt` và `docs/md/` trước khi làm vào mục 2 và mục 8 của `GEMINI.md`.
- File thay đổi: `GEMINI.md`, `NHAT_KY_HOAT_DONG.md`, `docs/nguon/huong-dan-them.txt`, `docs/md/huong-dan-them.md`, `docs/md/Case_Study_Omnichannel_Retail_Integration.md`, `docs/md/Case Study for System Integration.md`, `docs/md/HUong dẫn Case Study 02 SE445_New.md`, `docs/md/C2SE.26_Proposal_Edit.md`, `docs/md/Proposal_C2SE.10_KL_v1.0.md`.
- Kết quả kiểm tra: `python scripts/convert_docs.py` thoát mã 0; đã đọc xác minh nội dung `GEMINI.md`, `docs/nguon/huong-dan-them.txt` và `docs/md/huong-dan-them.md`.
- Còn lại: Chờ người dùng mở phiên mới để nạp `GEMINI.md` cập nhật và chốt 5 điểm kỹ thuật cho Case Study 02–04.

### 2026-12-07 07:47 (+07:00) — Bổ sung luật tích hợp/Docker/Postman và bộ chuyển đổi tài liệu sang Markdown
- Việc đã làm: Bổ sung mục 5, 6, 7, 8 vào `GEMINI.md`; tạo `docs/nguon/`, `docs/md/`, `scripts/convert_docs.py` và `tests/test_convert_docs.py`; cập nhật hướng dẫn trong `README.md`.
- File thay đổi: `GEMINI.md`, `README.md`, `NHAT_KY_HOAT_DONG.md`, `scripts/convert_docs.py`, `tests/test_convert_docs.py`, `docs/nguon/.gitkeep`, `docs/md/.gitkeep`.
- Kết quả kiểm tra: `python -m unittest -v tests/test_convert_docs.py` đạt 2/2 test (`OK`); `python scripts/convert_docs.py` thoát mã 0; `docker compose -f docker-compose.yml config` thoát mã 0.
- Còn lại: Người dùng mở phiên mới để nạp `GEMINI.md` cập nhật và đưa tài liệu case study vào `docs/nguon/`.

### 2026-12-07 07:42 (+07:00) — Dựng bộ khung đồ án trung lập (Docker + Postman)
- Việc đã làm: Tạo cấu trúc thư mục (`src/`, `tests/`, `docs/`, `specs/`, `postman/`), file cấu hình (`.gitignore`, `.env.example`, `.dockerignore`, `docker-compose.yml`), bộ Postman Collection + 2 Environment (`local`, `docker`), và `README.md`.
- File thay đổi: `.gitignore`, `.env.example`, `.dockerignore`, `docker-compose.yml`, `postman/integration-project.postman_collection.json`, `postman/local.postman_environment.json`, `postman/docker.postman_environment.json`, `README.md`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: `docker compose -f docker-compose.yml config` thoát mã 0 (`services: {}`); kiểm tra JSON bằng Python cho cả 3 file trong `postman/` đều hợp lệ.
- Còn lại: Chờ chốt case study thực tế để bổ sung `Dockerfile`, mã nguồn dịch vụ trong `src/` và cập nhật endpoint thật trong Postman.

### 2026-12-07 07:39 (+07:00) — Thiết lập cấu trúc quản trị dự án ban đầu
- Việc đã làm: Tạo 3 file gốc `GEMINI.md`, `NHAT_KY_HOAT_DONG.md`, `SO_TAY_KIEM_TRA_BUG.md` theo dự thảo đã được người dùng duyệt.
- File thay đổi: `GEMINI.md`, `NHAT_KY_HOAT_DONG.md`, `SO_TAY_KIEM_TRA_BUG.md`.
- Kết quả kiểm tra: Đã đọc kiểm tra từng file và xác nhận mã hóa UTF-8.
- Còn lại: Chờ người dùng cung cấp yêu cầu và công nghệ của dự án.

## Bài học rút ra
- `docker compose config` báo lỗi `services must be a mapping` nếu để `services:` trống chỉ có dòng chú thích; cần giữ `services: {}` khi chưa khai báo container.
- Có thể dùng `python-docx` (đã có sẵn) và thư viện chuẩn `zipfile` + `xml.etree.ElementTree` để chuyển `.docx` và `.pptx` sang Markdown gọn nhẹ mà không cần cài thêm `pandoc` hay `python-pptx`.
