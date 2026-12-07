# Nhật ký hoạt động — Tích Hợp Hệ Thống

## Trạng thái hiện tại (Bàn giao phiên)
- Đang dừng ở: Đã hoàn thành toàn bộ **Case Study 02** (Phân tích nghiệp vụ, Thiết kế kiến trúc tích hợp, Mô hình dữ liệu & Event Schema, Hợp đồng API OpenAPI 3.0), khởi tạo Git và đẩy lên GitHub (`https://github.com/kha0305/tich-hop-he-thong.git`).
- File đã xong: `GEMINI.md`, `NHAT_KY_HOAT_DONG.md`, `SO_TAY_KIEM_TRA_BUG.md`, `.gitignore`, `.env.example`, `.dockerignore`, `docker-compose.yml`, `README.md`, bộ `postman/*.json` (đã đồng bộ 10/10 endpoint với OpenAPI 3.0), `scripts/convert_docs.py`, `tests/test_convert_docs.py`, `specs/001-case-study-02/{spec.md,plan.md,tasks.md}`, `docs/architecture/{01-business-analysis.md,02-integration-architecture.md,03-data-model-and-events.md}`, `docs/api/{openapi.yaml,api-contracts.md}`.
- File đang dở: Không có.
- Lỗi đang dở: Không có.
- Bước tiếp theo: Chuyển sang **Case Study 03** (Containerization & Infrastructure Setup): lập spec/plan cho hạ tầng Docker Compose (Kong DB-less `kong.yml`, RabbitMQ + DLQ, PostgreSQL 1 container 4 logical DBs `init.sql`) và code khung các dịch vụ Python FastAPI (`integration-service`, `mock-wms`, `mock-crm`, `mock-tms`).

## Lịch sử hoạt động

### 2026-12-07 08:29 (+07:00) — Đồng bộ bộ Postman Collection và Environment theo hợp đồng API Case Study 02
- Việc đã làm: Cập nhật `postman/local.postman_environment.json`, `postman/docker.postman_environment.json` sang cổng Kong Gateway `8000` và bổ sung biến kiểm thử; cập nhật `postman/integration-project.postman_collection.json` phủ đủ 10/10 endpoint trong `docs/api/openapi.yaml` kèm `pm.test` kiểm tra mã trạng thái, SLA (`< 200ms`, `< 50ms`) và cấu trúc JSON.
- File thay đổi: `postman/local.postman_environment.json`, `postman/docker.postman_environment.json`, `postman/integration-project.postman_collection.json`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: Kiểm tra `json.loads` hợp lệ cả 3 file, khớp `10` requests với `10` paths trong `docs/api/openapi.yaml`, không chứa bí mật thật.
- Còn lại: Chuyển sang Case Study 03 (Docker Compose + Microservices nền tảng) khi người dùng yêu cầu.

### 2026-12-07 08:25 (+07:00) — Khởi tạo GitHub và hoàn thành Case Study 02 (System Analysis & Architecture)
- Việc đã làm: Khởi tạo Git cục bộ nhánh `main`, đẩy mốc ban đầu lên `https://github.com/kha0305/tich-hop-he-thong.git`; chốt 5 lựa chọn kỹ thuật vào `GEMINI.md` (Kong DB-less, Python FastAPI + HTML/TailwindCSS/Chart.js, 1 container PostgreSQL chia 4 logical DBs, Gemini API + fallback, bộ tài liệu Markdown + Mermaid + OpenAPI YAML); hoàn thành đặc tả, kế hoạch và bộ tài liệu kiến trúc/dữ liệu/API cho Case Study 02.
- File thay đổi: `GEMINI.md`, `NHAT_KY_HOAT_DONG.md`, `specs/001-case-study-02/{spec.md,plan.md,tasks.md}`, `docs/architecture/{01-business-analysis.md,02-integration-architecture.md,03-data-model-and-events.md}`, `docs/api/{openapi.yaml,api-contracts.md}`.
- Kết quả kiểm tra: Kiểm tra tồn tại toàn bộ 8 file mới, `yaml.safe_load` xác nhận `docs/api/openapi.yaml` hợp lệ (`10` paths), `python -m unittest -v tests/test_convert_docs.py` đạt 2/2 (`OK`), push GitHub thành công.
- Còn lại: Bắt đầu Case Study 03 (Docker Compose + Microservices nền tảng) khi người dùng yêu cầu.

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
- Khi phân tách tài liệu kiến trúc giữa Gateway/Client (`/api/v1/products/{sku}/stock`) và System API nội bộ (`/api/v1/wms/inventory/{sku}`), cần chuẩn hóa đồng bộ tên trường (`sku`, `unit_price`, `correlation_id`, `idempotency_key`) giữa `03-data-model-and-events.md` và `openapi.yaml` ngay từ đầu để tránh lệch hợp đồng khi code ở Case Study 03–04.
