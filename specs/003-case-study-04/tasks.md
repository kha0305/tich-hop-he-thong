# Danh sách việc (Tasks) — Case Study 04

- [x] **T01:** Tạo `src/ai-service/` (`Dockerfile`, `requirements.txt`, `app/mapper.py`, `app/main.py`) hỗ trợ JSON/XML + Gemini API + fallback bảng ánh xạ + kiểm tra schema `422`, định tuyến qua Kong `/api/v1/ai`.
- [x] **T02:** Bổ sung endpoint test `POST /api/v1/tms/test/fail-next` (chỉ bật khi `ALLOW_TEST_ENDPOINTS=true`) trong `src/mock-tms/` để minh họa Scenario 3 (retry 3 lần -> đẩy vào `q.dlq.orders`).
- [x] **T03:** Tạo `src/dashboard-service/` (`Dockerfile`, `requirements.txt`, `app/clients.py`, `app/main.py`, `app/static/index.html`) với SSE 3s, Docker Socket health, RabbitMQ queues + DLQ peek, biểu đồ Chart.js và 5 nút kích hoạt kịch bản (không emoji, chuẩn desktop/mobile).
- [x] **T04:** Tạo `scripts/aiops/testgen.py` và `scripts/aiops/aiops.py` (Gemini API + fallback nội bộ).
- [x] **T05:** Cập nhật `docker-compose.yml`, `infra/kong/kong.yml.template`, `postman/integration-project.postman_collection.json`, `README.md`.
- [x] **T06:** Viết `tests/test_case_study_04_services.py` và `tests/test_e2e_docker.py`, build `9/9` container `healthy`, kiểm tra giao diện Dashboard trên trình duyệt thật, chạy `testgen.py` + `aiops.py`, lập `docs/test-report/TEST-REPORT.md` và cập nhật `NHAT_KY_HOAT_DONG.md`.
