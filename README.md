# Đồ án Tích Hợp Hệ Thống — ABC Retail Omnichannel Integration

Nền tảng tích hợp bán lẻ đa kênh (Case Study 02–04) kết hợp **Kong API Gateway (DB-less)**, **RabbitMQ (EDA + DLQ)**, **Python FastAPI Microservices** và **PostgreSQL** (4 logical databases tách biệt).

- Tài liệu hướng dẫn chi tiết từng bước: xem [HUONG_DAN_CHAY.md](./HUONG_DAN_CHAY.md) hoặc [HUONG_DAN_CHAY.pdf](./HUONG_DAN_CHAY.pdf).
- Tài liệu giải thích toàn bộ kiến trúc & LLM: xem [GIAI_THICH_TOAN_BO_HE_THONG.pdf](./docs/architecture/GIAI_THICH_TOAN_BO_HE_THONG.pdf).

## Cấu trúc thư mục
- `src/`: Mã nguồn và `Dockerfile` của từng dịch vụ (`integration-service`, `mock-wms`, `mock-crm`, `mock-tms`, `ai-service`, `dashboard-service`).
- `infra/`: Cấu hình hạ tầng (`infra/postgres/init-dbs.sh`, `infra/kong/kong.yml.template`).
- `tests/`: Bộ kiểm thử đơn vị và tích hợp (`python -m unittest discover -s tests -v`).
- `docs/`: Tài liệu phân tích kiến trúc, dữ liệu (`docs/architecture/`), hợp đồng OpenAPI (`docs/api/`), báo cáo kiểm thử (`docs/test-report/`), tài liệu nguồn (`docs/nguon/`) và bản Markdown (`docs/md/`).
- `scripts/`: Công cụ hỗ trợ (`scripts/init-env.bat`, `scripts/init-env.ps1`, `scripts/convert_docs.py`, `scripts/reset-db.ps1`, `scripts/aiops/testgen.py`, `scripts/aiops/aiops.py`).
- `specs/`: Đặc tả và kế hoạch triển khai theo quy trình `spec-ponytail`.
- `postman/`: Bộ Collection và Environment để kiểm thử API trên Postman.
- `docker-compose.yml`: Điều phối 9 containers (`postgres`, `rabbitmq`, `mock-wms`, `mock-crm`, `mock-tms`, `integration-service`, `ai-service`, `kong-gateway`, `dashboard-service`).
- `.env.example`: Mẫu biến môi trường (không chứa bí mật thật).

## Thiết lập và Chạy với Docker Compose (Case Study 03–04)
1. Mở **Docker Desktop** trên Windows và chờ Docker Engine sẵn sàng.
2. Tạo nhanh `.env` với mật khẩu và khóa bảo mật ngẫu nhiên (bấm đúp `scripts\init-env.bat` hoặc chạy lệnh bên dưới — không commit `.env` lên Git):
   ```powershell
   .\scripts\init-env.bat
   ```
   *(Hoặc chạy `.\scripts\init-env.ps1` / `Copy-Item .env.example .env` và tự điền giá trị.)*
3. Kiểm tra cấu hình và khởi chạy toàn bộ 9 containers:
   ```powershell
   docker compose config
   docker compose up -d --build
   docker compose ps
   ```
4. Giao diện **CEO Monitoring Dashboard** mở tại `http://localhost:3000`; **RabbitMQ Management** tại `http://localhost:15672`; **Kong API Gateway** tại `http://localhost:8000`.
5. Chạy trợ lý AIOps & sinh test Postman bằng AI:
   ```powershell
   python scripts/aiops/testgen.py
   python scripts/aiops/aiops.py --container abc-mock-tms --lines 30
   ```
6. Reset dữ liệu mẫu nhanh khi demo hoặc dừng container:
   ```powershell
   .\scripts\reset-db.ps1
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
