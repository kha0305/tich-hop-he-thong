# Danh sách việc (Tasks) & Đối chiếu — Case Study 02

## 1. Danh sách công việc tuần tự

- [x] **T01:** Cập nhật thông tin công nghệ đã chốt vào `GEMINI.md` (mục 4).
  - *Kiểm chứng:* Đọc lại `GEMINI.md` xác nhận đúng 5 quyết định kỹ thuật, không làm mất luật cũ.
- [x] **T02:** Viết đặc tả `specs/001-case-study-02/spec.md` (Constitution, bối cảnh, FR/NFR, tiêu chí nghiệm thu AC-01..AC-05).
  - *Kiểm chứng:* Đối chiếu đủ 10 FR và 7 NFR khớp với `docs/md/huong-dan-them.md` và `Case Study for System Integration.md`.
- [x] **T03:** Viết `specs/001-case-study-02/plan.md` và `tasks.md` (kèm bảng Analyze bên dưới).
  - *Kiểm chứng:* Mọi file đầu ra và yêu cầu đều có task tương ứng.
- [x] **T04:** Viết `docs/architecture/01-business-analysis.md` (phụ thuộc T02, T03) — bao phủ `FR-01`, `AC-01`.
  - *Kiểm chứng:* Có phân tích đầy đủ 5 hệ thống (CRM, WMS, POS, TMS, E-commerce), hiện trạng Point-to-Point (30 ngày, 25 đơn/giờ) và sơ đồ Mermaid so sánh.
- [x] **T05:** Viết `docs/architecture/02-integration-architecture.md` (phụ thuộc T04) — bao phủ `FR-02`..`FR-07`, `NFR-01`..`NFR-05`, `AC-02`.
  - *Kiểm chứng:* Có sơ đồ Mermaid cho Kiến trúc tổng thể, Luồng đồng bộ (tra cứu tồn kho), Luồng bất đồng bộ (`order.created` + Retry 3 lần + DLQ), Luồng Batch (00:00, batch 100) và Luồng thu thập/kích hoạt cho CEO Dashboard.
- [x] **T06:** Viết `docs/architecture/03-data-model-and-events.md` (phụ thuộc T05) — bao phủ `FR-08`, `FR-09`, `NFR-05`, `NFR-06`, `AC-03`.
  - *Kiểm chứng:* Có Canonical Data Model, quy tắc AI Mapping POS cũ -> chuẩn mới, ERD Mermaid cho 4 databases (`order_db`, `wms_db`, `crm_db`, `tms_db`), và JSON schema đầy đủ cho 5 sự kiện + DLQ.
- [x] **T07:** Viết `docs/api/openapi.yaml` và `docs/api/api-contracts.md` (phụ thuộc T06) — bao phủ `FR-10`, `NFR-01`..`NFR-07`, `AC-04`.
  - *Kiểm chứng:* Kiểm tra `yaml.safe_load` hợp lệ (`10` paths), đủ toàn bộ endpoint Experience/Process/System/AI/Auth, cấu trúc lỗi thống nhất, và bảng ánh xạ 5 Scenarios (10/10 điểm).
- [x] **T08:** Đối chiếu nghiệm thu chéo (Converge), cập nhật `NHAT_KY_HOAT_DONG.md` và đồng bộ GitHub (phụ thuộc T04..T07) — bao phủ `AC-05`.
  - *Kiểm chứng:* Rà soát liên kết, UTF-8, không emoji, chạy `unittest` đạt 2/2, commit & push lên nhánh `main`.

## 2. Phân tích đối chiếu Spec <-> Plan <-> Tasks (Analyze)
| Mã yêu cầu trong `spec.md` | Task thực hiện | File đầu ra tương ứng | Ghi chú / Gap |
| --- | --- | --- | --- |
| `FR-01`, `AC-01` | T04 | `docs/architecture/01-business-analysis.md` | Khớp hoàn toàn |
| `FR-02`..`FR-07`, `NFR-01`..`NFR-05`, `AC-02` | T05 | `docs/architecture/02-integration-architecture.md` | Khớp hoàn toàn |
| `FR-08`, `FR-09`, `NFR-05`, `NFR-06`, `AC-03` | T06 | `docs/architecture/03-data-model-and-events.md` | Khớp hoàn toàn |
| `FR-10`, `NFR-01`..`NFR-07`, `AC-04` | T07 | `docs/api/openapi.yaml`, `docs/api/api-contracts.md` | Khớp hoàn toàn |
| `AC-05` | T08 | Toàn bộ tài liệu + `NHAT_KY_HOAT_DONG.md` | Kiểm tra ở bước cuối |
