# Danh sách việc (Tasks) — Case Study 03

- [x] **T01:** Lập `specs/002-case-study-03/spec.md`, `plan.md`, `tasks.md`.
- [x] **T02:** Tạo `infra/postgres/init-dbs.sh` (4 DBs + seed data) và `infra/kong/kong.yml.template` (JWT + Rate Limit + Routes).
- [x] **T03:** Xây dựng `src/mock-wms/`, `src/mock-crm/`, `src/mock-tms/` (FastAPI APIs + RabbitMQ consumer idempotent + Dockerfile).
- [x] **T04:** Xây dựng `src/integration-service/` (FastAPI APIs + RabbitMQ publisher + check WMS + Dockerfile).
- [x] **T05:** Cập nhật `.env.example` và `docker-compose.yml` với `healthcheck` thật cho 7 containers, chạy `docker compose config`.
- [x] **T06:** Viết và chạy `tests/test_case_study_03_services.py` (đạt 6/6 toàn bộ suite).
- [x] **T07:** Chạy `docker compose up -d --build` (đã bật Docker Desktop), kiểm tra 7/7 container `healthy` và test luồng liên container + concurrency + `reset-db.ps1`.
- [x] **T08:** Cập nhật `README.md`, `NHAT_KY_HOAT_DONG.md` và push GitHub mốc mã nguồn Case Study 03.
