# Kế hoạch triển khai — Case Study 03

## 1. Cấu trúc tệp triển khai
- `infra/postgres/init.sql`: Tạo 4 user & 4 logical DBs (`order_db`, `wms_db`, `crm_db`, `tms_db`), tạo bảng theo ERD và nạp seed data (`SKU-ITEM-A`, `CUST-8899`).
- `infra/kong/kong.yml`: Cấu hình Kong Gateway DB-less (`3.x` declarative format `_format_version: "3.0"`), định nghĩa consumer JWT, các route công khai (`/health`, `/api/v1/auth/token`), route bảo vệ (`/api/v1/products`, `/api/v1/orders`), plugin `jwt`, `rate-limiting` và `correlation-id`.
- `src/mock-wms/`: `Dockerfile`, `requirements.txt`, `app/{__init__.py,config.py,db.py,errors.py,main.py,consumer.py}`.
- `src/mock-crm/`: `Dockerfile`, `requirements.txt`, `app/{__init__.py,config.py,db.py,errors.py,main.py,consumer.py}`.
- `src/mock-tms/`: `Dockerfile`, `requirements.txt`, `app/{__init__.py,config.py,db.py,errors.py,main.py,consumer.py}`.
- `src/integration-service/`: `Dockerfile`, `requirements.txt`, `app/{__init__.py,config.py,db.py,errors.py,broker.py,main.py}`.
- `.env.example`, `docker-compose.yml`, `README.md`.
- `tests/test_case_study_03_services.py`: Kiểm thử độc lập bằng FastAPI `TestClient` và mock DB/broker cho cả 4 services (cấp JWT, kiểm tra tồn kho, tạo đơn `202 Accepted`, xác thực `X-API-Key`, idempotency, cấu trúc lỗi 4 trường).

## 2. Thứ tự thực hiện và kiểm chứng
1. Tạo `infra/postgres/init.sql` và `infra/kong/kong.yml` -> kiểm tra cú pháp YAML.
2. Tạo `src/mock-wms`, `src/mock-crm`, `src/mock-tms` -> chạy kiểm tra import & cú pháp Python.
3. Tạo `src/integration-service` -> chạy kiểm tra import & cú pháp Python.
4. Cập nhật `.env.example` và `docker-compose.yml` -> chạy `docker compose config`.
5. Chạy unit tests trong `tests/` -> cập nhật `README.md`, `NHAT_KY_HOAT_DONG.md`; nếu Docker Desktop đã chạy thì thực hiện `docker compose up -d --build` và kiểm tra kết nối thật giữa các container.
