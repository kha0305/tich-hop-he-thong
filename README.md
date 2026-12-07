# Đồ án Tích Hợp Hệ Thống — ABC Retail Omnichannel Integration

Nền tảng tích hợp bán lẻ đa kênh (Case Study 02–04) kết hợp **Kong API Gateway (DB-less)**, **RabbitMQ (EDA + DLQ)**, **Python FastAPI Microservices** và **PostgreSQL** (4 logical databases tách biệt).

## Cấu trúc thư mục
- `src/`: Mã nguồn và `Dockerfile` của từng dịch vụ (`integration-service`, `mock-wms`, `mock-crm`, `mock-tms`).
- `infra/`: Cấu hình hạ tầng (`infra/postgres/init-dbs.sh`, `infra/kong/kong.yml.template`).
- `tests/`: Bộ kiểm thử đơn vị và tích hợp (`python -m unittest discover -s tests -v`).
- `docs/`: Tài liệu phân tích kiến trúc, dữ liệu (`docs/architecture/`), hợp đồng OpenAPI (`docs/api/`), tài liệu nguồn (`docs/nguon/`) và bản Markdown (`docs/md/`).
- `scripts/`: Công cụ hỗ trợ (`scripts/convert_docs.py` chuyển tài liệu sang Markdown).
- `specs/`: Đặc tả và kế hoạch triển khai theo quy trình `spec-ponytail`.
- `postman/`: Bộ Collection và Environment để kiểm thử API trên Postman.
- `docker-compose.yml`: Điều phối 7 containers (`postgres`, `rabbitmq`, `mock-wms`, `mock-crm`, `mock-tms`, `integration-service`, `kong-gateway`).
- `.env.example`: Mẫu biến môi trường (không chứa bí mật thật).

## Thiết lập và Chạy với Docker Compose (Case Study 03)
1. Mở **Docker Desktop** trên Windows và chờ Docker Engine sẵn sàng.
2. Sao chép `.env.example` thành `.env` và điền mật khẩu / secret cục bộ (không commit `.env` lên Git):
   ```powershell
   Copy-Item .env.example .env
   ```
3. Kiểm tra cấu hình và khởi chạy toàn bộ 7 containers:
   ```powershell
   docker compose config
   docker compose up -d --build
   docker compose ps
   ```
4. Giao diện quản trị RabbitMQ mở tại `http://localhost:15672` (tài khoản cấu hình trong `.env`).
5. Dừng và dọn container (thêm `-v` nếu muốn tạo lại database từ đầu):
   ```powershell
   docker compose down
   ```

## Kiểm thử nhanh
- Chạy unit tests không cần Docker:
  ```powershell
  python -m unittest discover -s tests -v
  ```
- Dùng Postman: Import 3 file trong `postman/`, chọn môi trường **ABC Retail - Local**, điền `client_secret` và `internal_api_key` khớp file `.env`, rồi chạy tuần tự từ thư mục `01. Health Check` -> `02. Auth - Lấy JWT Token` -> `03.` -> `04.`.

## Đồng bộ tài liệu môn học
1. Chép tài liệu gốc vào `docs/nguon/` (hoặc cập nhật `docs/nguon/huong-dan-them.txt`).
2. Chạy lệnh chuyển đổi sang Markdown trong `docs/md/`:
   ```powershell
   python scripts/convert_docs.py
   ```
