# Nhật ký hoạt động — Tích Hợp Hệ Thống

## Trạng thái hiện tại (Bàn giao phiên)
- Đang dừng ở: Đã hoàn thành mở rộng dữ liệu mẫu (`15` SKU, `10` khách hàng, `12` đơn hàng đồng bộ 4 DB dùng chung cho cả khởi tạo mới và `reset-db.ps1`), cập nhật hướng dẫn cài máy trắng (`WSL 2`, `winget`, `Docker Desktop Settings`, `Python`) ra `HUONG_DAN_CHAY.{md,pdf}`, kiểm chứng `docker compose down -v && up -d --build` (`9/9` `healthy`) và đạt `18/18` tests (`OK`).
- File đã xong: Toàn bộ mã nguồn, hạ tầng Docker, bộ seed `infra/postgres/seed/**`, `scripts/{init-env.bat,init-env.ps1,reset-db.ps1,convert_docs.py,aiops/*}`, `HUONG_DAN_CHAY.{md,pdf}`, `docs/**`, `tests/**`, `postman/**`.
- File đang dở: Không có.
- Lỗi đang dở: Không có.
- Bước tiếp theo: Sẵn sàng bảo vệ đồ án hoặc cài đặt nhanh trên máy mới theo `HUONG_DAN_CHAY.pdf`.

## Lịch sử hoạt động

### 2026-12-07 15:26 (+07:00) — Bổ sung bảng Yêu cầu cấu hình máy vào `HUONG_DAN_CHAY.{md,pdf}`
- Việc đã làm: Đo trực tiếp tài nguyên qua `docker stats` (`~1.31 GiB` RAM cho `9` container) và `docker system df` (`~2.35 GB` ảnh + volume + cache); thêm bảng yêu cầu cấu hình (OS, CPU/BIOS Virtualization, RAM, Ổ cứng, Cổng mạng, Internet) kèm cách kiểm tra Virtualization vào đầu `HUONG_DAN_CHAY.md`, xuất lại `HUONG_DAN_CHAY.pdf` và push GitHub.
- File thay đổi: `HUONG_DAN_CHAY.md`, `HUONG_DAN_CHAY.pdf`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: `INLINE_LIST_BUGS: 0`, xuất PDF thành công, `13/13` unit tests đạt `OK`, push thành công lên `main`.
- Còn lại: Không có.

### 2026-12-07 15:21 (+07:00) — Mở rộng dữ liệu mẫu dùng chung và hoàn thiện hướng dẫn cài đặt từ máy trắng
- Việc đã làm: Tạo 4 file SQL mẫu dùng chung `infra/postgres/seed/{order_db,wms_db,crm_db,tms_db}.sql` (`15` SKU, `10` khách hàng, `12` đơn hàng lịch sử); nối `init-dbs.sh`, `docker-compose.yml` và `scripts/reset-db.ps1` dùng chung bộ file này; bổ sung hướng dẫn chi tiết cho máy trắng chưa cài gì (`WSL 2`, `winget install`, `Docker Desktop Settings`, `Python PATH` & `pip`) vào `HUONG_DAN_CHAY.{md,pdf}`.
- File thay đổi: `infra/postgres/seed/*.sql`, `infra/postgres/init-dbs.sh`, `docker-compose.yml`, `scripts/reset-db.ps1`, `HUONG_DAN_CHAY.{md,pdf}`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: Chạy `docker compose down -v && docker compose up -d --build` khởi tạo mới `9/9` container `healthy`; xác nhận DB có `15` SKU, `10` khách hàng, `12` đơn, `11` vận đơn; `RUN_E2E=1 python -m unittest discover -s tests -v` đạt `18/18` (`OK`, `16.251s`); `scripts/reset-db.ps1` hoạt động sạch.
- Còn lại: Không có.

### 2026-12-07 15:12 (+07:00) — Tạo tài liệu hướng dẫn chạy và kiểm thử từng bước (`HUONG_DAN_CHAY.{md,pdf}`)
- Việc đã làm: Tạo `HUONG_DAN_CHAY.md` và xuất bản `HUONG_DAN_CHAY.pdf` đầy đủ từ Bước 0 đến Bước 7 (cài máy mới, `init-env.bat`, Docker Desktop chuột & lệnh, dữ liệu mẫu, hướng dẫn chi tiết 5 kịch bản trên CEO Dashboard, Postman từng bước, test tự động, RabbitMQ UI, AIOps và bảng xử lý sự cố); cập nhật liên kết trong `README.md`.
- File thay đổi: `HUONG_DAN_CHAY.md`, `HUONG_DAN_CHAY.pdf`, `README.md`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: `INLINE_LIST_BUGS: 0`, xuất PDF thành công, unit tests đạt `13/13` và push GitHub thành công.
- Còn lại: Không có.

### 2026-12-07 15:05 (+07:00) — Đổi giao diện CEO Dashboard sang tông trắng be dịu mắt
- Việc đã làm: Chuyển toàn bộ bảng màu của `src/dashboard-service/app/static/index.html` từ nền tối sang tông trắng be (`#FAF7F2` nền, `#FFFDF9` thẻ, viền `#E5DEC9`, chữ `stone-800/900`), đồng bộ màu chữ biểu đồ Chart.js, thẻ DLQ, SSE badge và modal; build lại `dashboard-service` và kiểm tra trình duyệt Chrome headless + reset DB.
- File thay đổi: `src/dashboard-service/app/static/index.html`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: Chrome headless xác nhận nền `rgb(250, 247, 242)`, `SSE LIVE (3s)`, `DESKTOP_OVERFLOW: False`, `MOBILE_OVERFLOW: False`, `SEVERE_CONSOLE_ERRORS: 0`; `13/13` unit tests đạt `OK`.
- Còn lại: Không có.

### 2026-12-07 15:02 (+07:00) — Bổ sung script tự sinh `.env` cho máy mới (`scripts/init-env.bat` và `scripts/init-env.ps1`)
- Việc đã làm: Tạo `scripts/init-env.ps1` tự sinh toàn bộ mật khẩu PostgreSQL/RabbitMQ, `JWT_SECRET`, `INTERNAL_API_KEY`, `AUTH_CLIENT_SECRET` bằng `RandomNumberGenerator` (UTF-8 không BOM, tránh ghi đè `.env` đang có) và `scripts/init-env.bat` (bỏ qua ExecutionPolicy để bấm đúp chạy trực tiếp trên Windows); cập nhật `README.md` và xuất lại `docs/architecture/GIAI_THICH_TOAN_BO_HE_THONG.pdf`.
- File thay đổi: `scripts/init-env.bat`, `scripts/init-env.ps1`, `README.md`, `docs/architecture/GIAI_THICH_TOAN_BO_HE_THONG.{md,pdf}`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: Kiểm tra chạy `scripts/init-env.ps1` và `scripts/init-env.bat` trên tệp tạm + chế độ không tham số đều thoát mã `0`; `python -m unittest discover -s tests -v` đạt `13/13` unit tests; push thành công lên `main`.
- Còn lại: Không có.

### 2026-12-07 14:51 (+07:00) — Tạo tài liệu PDF giải thích toàn bộ hệ thống (kèm sơ đồ kiến trúc và phần LLM)
- Việc đã làm: Soạn tài liệu đầy đủ 8 phần tại `docs/architecture/GIAI_THICH_TOAN_BO_HE_THONG.md` (gồm Docker 9 container, từng luồng chạy, chống lỗi overselling/DLQ, phần riêng về LLM Gemini API + 4 lớp an toàn/fallback, CEO Dashboard, 4 DBs, câu hỏi bảo vệ đồ án và 2 sơ đồ kiến trúc/luồng xử lý); xuất file PDF chuẩn A4 có sơ đồ vector SVG tại `docs/architecture/GIAI_THICH_TOAN_BO_HE_THONG.pdf`; chuẩn bị commit và push toàn bộ mốc Case Study 03–04 lên GitHub.
- File thay đổi: `docs/architecture/GIAI_THICH_TOAN_BO_HE_THONG.{md,pdf}`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: `GIAI_THICH_TOAN_BO_HE_THONG.pdf` xuất thành công (`456069` bytes).
- Còn lại: Chạy test cuối và push lên nhánh `main` trên GitHub.

### 2026-12-07 14:37 (+07:00) — Kích hoạt và xác minh Gemini API thật (`gemini-3-flash-preview`)
- Việc đã làm: Khởi động lại `abc-ai-service` để nạp `GEMINI_API_KEY` từ `.env`; phát hiện `gemini-2.0-flash` bị API trả `404` nên cập nhật model mặc định sang `gemini-3-flash-preview` (hỗ trợ biến `GEMINI_MODEL`), tăng timeout và bỏ nuốt lỗi im lặng trong `mapper.py`; sửa `_load_env_key` trong `scripts/aiops/` (`if key in os.environ:`); cập nhật `SO_TAY_KIEM_TRA_BUG.md` và `docs/test-report/TEST-REPORT.md`.
- File thay đổi: `src/ai-service/app/mapper.py`, `src/dashboard-service/app/clients.py`, `infra/kong/kong.yml.template`, `scripts/aiops/{testgen.py,aiops.py}`, `tests/test_e2e_docker.py`, `SO_TAY_KIEM_TRA_BUG.md`, `docs/test-report/TEST-REPORT.md`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: `POST http://localhost:8004/api/v1/ai/map-pos` trả `200` với `mapping_source: "gemini"` (`2305ms`); `scripts/aiops/aiops.py` trả `source: "gemini"`; `RUN_E2E=1 python -m unittest discover -s tests -v` đạt `18/18` (`OK`, `9.292s`); `docker compose ps` đạt `9/9` container `healthy`.
- Còn lại: Không còn hạng mục dang dở.

### 2026-12-07 14:02 (+07:00) — Hoàn thành Case Study 04: AI Data Mapping, CEO Monitoring Dashboard, AIOps và Báo cáo Kiểm thử
- Việc đã làm: Xây dựng `src/ai-service/` (JSON/XML POS mapping + Gemini API + rule-fallback + validate `422`), bổ sung endpoint giả lập lỗi DLQ `POST /api/v1/tms/test/fail-next` cho `src/mock-tms/`, xây dựng `src/dashboard-service/` (FastAPI + HTML/Tailwind/Chart.js + SSE `3s` + Docker Socket + RabbitMQ Management API + DLQ peek + 5 kịch bản demo), tạo `scripts/aiops/{testgen.py,aiops.py}`, mở rộng `infra/kong/kong.yml.template`, `docker-compose.yml`, `.env.example`, `docs/api/openapi.yaml`, `postman/`, `README.md`; viết `tests/test_case_study_04_services.py` và `tests/test_e2e_docker.py`; kiểm thử trình duyệt thật Chrome headless và sửa 2 lỗi UI (`sticky` header & `404 /favicon.ico`); lập `docs/test-report/TEST-REPORT.md`.
- File thay đổi: `src/ai-service/**`, `src/dashboard-service/**`, `src/mock-tms/app/{consumer.py,main.py}`, `scripts/aiops/{testgen.py,aiops.py}`, `postman/{integration-project.postman_collection.json,ai-generated.postman_collection.json}`, `infra/kong/kong.yml.template`, `docker-compose.yml`, `.env.example`, `docs/api/openapi.yaml`, `docs/test-report/TEST-REPORT.md`, `tests/{test_case_study_04_services.py,test_e2e_docker.py}`, `specs/003-case-study-04/*`, `SO_TAY_KIEM_TRA_BUG.md`, `NHAT_KY_HOAT_DONG.md`, `README.md`.
- Kết quả kiểm tra: `docker compose ps` đạt `9/9` container `healthy`; `RUN_E2E=1 python -m unittest discover -s tests -v` đạt `18/18` (`OK`, `5.072s`); kiểm thử Chrome headless đạt `0` lỗi console `SEVERE` và không tràn ngang trên desktop/mobile; `scripts/aiops/testgen.py` sinh `16` items; `scripts/aiops/aiops.py` chẩn đoán đúng log `abc-mock-tms`.
- Còn lại: Không còn hạng mục code dang dở.

### 2026-12-07 13:52 (+07:00) — Nghiệm thu T07 Case Study 03 trên Docker thật và lập đặc tả/kế hoạch Case Study 04
- Việc đã làm: Tạo `.env` cục bộ; chạy `docker compose up -d --build` dựng 7 container (`abc-postgres`, `abc-rabbitmq`, `abc-mock-wms`, `abc-mock-crm`, `abc-mock-tms`, `abc-integration-service`, `abc-kong-gateway`); kiểm thử E2E qua Kong cổng `8000` (`/health`, `401` khi thiếu JWT, `200` token, tồn kho `48.4ms < 200ms`, đặt đơn `202 -> CONFIRMED`, WMS trừ kho `100 -> 98`, CRM cộng điểm `100 -> 130`, TMS `PENDING_PICKUP`, oversell `409`); kiểm thử đồng thời `10` request x `5` trên `SKU123` (tồn `30`) ra đúng `6` đơn `202` và `4` đơn `409`, tồn kho về `0`; chạy `scripts/reset-db.ps1`; cập nhật `specs/002-case-study-03/tasks.md` (`T07` xong) và lập `specs/003-case-study-04/{spec.md,plan.md}`.
- File thay đổi: `.env` (cục bộ, ignored), `specs/002-case-study-03/tasks.md`, `specs/003-case-study-04/{spec.md,plan.md}`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: `docker compose ps` đạt `7/7` container `healthy`; luồng E2E và concurrency đạt 100%; `scripts/reset-db.ps1` khôi phục dữ liệu mẫu thành công.
- Còn lại: Chờ người dùng duyệt kế hoạch `specs/003-case-study-04/plan.md` để viết code Case Study 04.

### 2026-12-07 13:42 (+07:00) — Nâng cấp Case Study 03: giữ hàng nguyên tử, Retry 3 lần trước DLQ, Saga và đồng bộ tài liệu/Postman
- Việc đã làm: Bổ sung bảng `wms_reservations`, `order_processed_events`, `crm_processed_events`, `tms_processed_events` vào `infra/postgres/init-dbs.sh`; thêm `POST /api/v1/wms/inventory/reserve`, `/release`, `GET /api/v1/wms/reservations/{order_id}` (chống bán vượt đồng thời); cập nhật `integration-service` dùng giữ hàng nguyên tử, `channel.confirm_delivery()`, tự nhả hàng + đánh đơn `FAILED` khi broker sập (`503 BROKER_UNAVAILABLE`), bổ sung `GET /api/v1/orders/stats` và đồng bộ trạng thái `CONFIRMED`; thêm cơ chế retry `3` lần (`x-retry`) trước khi đẩy DLX cho 3 consumer (`mock-wms`, `mock-crm`, `mock-tms`) kèm xử lý `order.failed` và `GET` tra cứu khách hàng/vận đơn; tạo `scripts/reset-db.ps1`; cập nhật `docs/api/openapi.yaml`, `docs/api/api-contracts.md`, `postman/integration-project.postman_collection.json` và mở rộng `tests/test_case_study_03_services.py`.
- File thay đổi: `infra/postgres/init-dbs.sh`, `src/mock-wms/app/{db.py,main.py,consumer.py}`, `src/mock-crm/app/{db.py,main.py,consumer.py}`, `src/mock-tms/app/{db.py,main.py,consumer.py}`, `src/integration-service/app/{broker.py,db.py,main.py}`, `docker-compose.yml`, `scripts/reset-db.ps1`, `docs/api/{openapi.yaml,api-contracts.md}`, `postman/integration-project.postman_collection.json`, `tests/test_case_study_03_services.py`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: `python -m unittest discover -s tests -v` đạt `10/10` (`OK`); `docker compose -f docker-compose.yml config --quiet` thoát mã `0`; kiểm tra parse hợp lệ `openapi.yaml` (`16` paths) và Postman Collection (`6` folders). Chưa chạy `docker compose up -d --build` do Docker Desktop Daemon chưa bật.
- Còn lại: Bật Docker Desktop để chạy `T07`, sau đó lập đặc tả & triển khai Case Study 04.

### 2026-12-07 13:37 (+07:00) — Hỗ trợ chuyển đổi `.zip` sang Markdown và đối chiếu gói tham khảo Case Study 02–04
- Việc đã làm: Mở rộng `scripts/convert_docs.py` và `tests/test_convert_docs.py` để chuyển tệp văn bản/mã nguồn trong `.zip` sang `docs/md/`; chuyển `docs/nguon/IS-CaseStudy02-Case04-Full-v4.2.zip` và `docs/nguon/C1SE.90_PROPOSAL_SmartLost&FoundHub_ver1.0.docx` sang `docs/md/`; đọc đối chiếu chi tiết gói tham khảo với kiến trúc và mã nguồn hiện tại của dự án.
- File thay đổi: `scripts/convert_docs.py`, `tests/test_convert_docs.py`, `docs/md/IS-CaseStudy02-Case04-Full-v4.2/**`, `docs/md/C1SE.90_PROPOSAL_SmartLost&FoundHub_ver1.0.md`, `NHAT_KY_HOAT_DONG.md`.
- Kết quả kiểm tra: `python -m unittest discover -s tests -v` đạt `7/7` tests (`OK`); `python scripts/convert_docs.py` thoát mã `0`.
- Còn lại: Chờ người dùng duyệt phương án khắc phục các điểm còn thiếu khi đối chiếu (chống oversell `reserve`, retry `3` lần trước DLQ, cập nhật trạng thái đơn) và triển khai Case Study 04 / `T07`.

### 2026-12-07 08:42 (+07:00) — Xây dựng mã nguồn Microservices, Dockerfiles và Docker Compose (Case Study 03 — chờ Docker Desktop)
- Việc đã làm: Tạo cấu hình PostgreSQL 4 logical DBs (`infra/postgres/init-dbs.sh` chuẩn LF), Kong Gateway DB-less (`infra/kong/kong.yml.template` JWT + Rate Limiting + Correlation ID), 4 dịch vụ Python FastAPI (`mock-wms`, `mock-crm`, `mock-tms`, `integration-service`) kèm `Dockerfile` riêng, cập nhật `.env.example`, `docker-compose.yml`, `README.md` và viết bộ kiểm thử `tests/test_case_study_03_services.py`.
- File thay đổi: `.gitattributes`, `.env.example`, `docker-compose.yml`, `README.md`, `NHAT_KY_HOAT_DONG.md`, `infra/**`, `src/**`, `specs/002-case-study-03/**`, `tests/test_case_study_03_services.py`.
- Kết quả kiểm tra: `docker compose -f docker-compose.yml config --quiet` thoát mã `0`; `python -m unittest discover -s tests -v` đạt `6/6` tests (`OK`). Chưa thể chạy `docker compose up -d --build` do Docker Desktop Daemon chưa bật.
- Còn lại: Người dùng mở Docker Desktop để hoàn tất bước `T07` (build, kiểm tra container `healthy` và test kết nối liên container).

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
- Image `python:3.11-slim` không có sẵn `curl`/`wget`, nên dùng `python -c "import urllib.request; ..."` cho `healthcheck` Docker; Kong Admin mặc định dùng cổng `8001` dễ đụng với `mock-wms` nên cần tắt `KONG_ADMIN_LISTEN=off` ở môi trường demo hoặc đổi cổng map.
- Trên Windows, script `.sh` mount vào Linux container (`/docker-entrypoint-initdb.d/`) phải dùng line ending `LF` (`\n`) và khóa bằng `.gitattributes` để tránh lỗi `\r` khi Postgres khởi tạo database.
- Khi dùng Kong DB-less mount file template từ host, nếu chỉ thay đổi file `.template` thì cần `--force-recreate kong-gateway` để entrypoint render lại `/tmp/kong.yml` mới.
- Kiểm thử trình duyệt thật (Chrome headless) phát hiện sớm lỗi `sticky` header che nút khi cuộn và `404 /favicon.ico` trên console mà unit test thuần API không thấy được.
