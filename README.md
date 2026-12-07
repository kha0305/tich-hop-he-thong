# Đồ án Tích Hợp Hệ Thống

Bộ khung khởi tạo chuẩn cho đồ án môn Tích Hợp Hệ Thống, tích hợp sẵn cấu trúc Docker Compose và Postman Collection để sẵn sàng triển khai ngay khi chốt case study và công nghệ.

## Cấu trúc thư mục
- `src/`: Mã nguồn các dịch vụ / mô-đun tích hợp (chia theo dịch vụ hoặc domain).
- `tests/`: Bộ kiểm thử đơn vị và kiểm thử tích hợp.
- `docs/`: Tài liệu kiến trúc, hợp đồng API, sơ đồ tích hợp:
  - `docs/nguon/`: Nơi đặt tài liệu gốc môn học (`.docx`, `.pptx`, `.pdf`, `.html`, `.txt`, `.csv`, ảnh...).
  - `docs/md/`: Bản Markdown gọn nhẹ được sinh ra để đọc nhanh và tiết kiệm ngữ cảnh.
- `scripts/`: Công cụ hỗ trợ (có sẵn `scripts/convert_docs.py` chuyển tài liệu sang Markdown).
- `specs/`: Đặc tả từng tính năng theo quy trình `spec-ponytail`.
- `postman/`: Bộ Collection và Environment để kiểm thử API trên Postman.
- `docker-compose.yml`: Khung điều phối container cho các dịch vụ và cơ sở dữ liệu.
- `.env.example`: Mẫu biến môi trường (không chứa bí mật thật).

## Thiết lập ban đầu
1. Sao chép `.env.example` thành `.env` và điền thông số cục bộ (không commit `.env` lên Git):
   ```powershell
   Copy-Item .env.example .env
   ```
2. Khi chốt công nghệ và case study:
   - Cập nhật mục 4 trong `GEMINI.md`.
   - Thêm mã nguồn và `Dockerfile` cho từng dịch vụ trong `src/`.
   - Bỏ `{}` ở dòng `services: {}` và mở chú thích các service tương ứng trong `docker-compose.yml`.

## Chạy với Docker Compose
- Kiểm tra cấu hình:
  ```powershell
  docker compose config
  ```
- Khởi chạy các container sau khi đã khai báo service:
  ```powershell
  docker compose up -d --build
  ```
- Dừng và dọn container:
  ```powershell
  docker compose down
  ```

## Sử dụng Postman
1. Mở Postman, chọn **Import** và nạp 3 file trong thư mục `postman/`:
   - `postman/integration-project.postman_collection.json`
   - `postman/local.postman_environment.json`
   - `postman/docker.postman_environment.json`
2. Chọn môi trường **Tích Hợp Hệ Thống - Local** hoặc **Tích Hợp Hệ Thống - Docker** ở góc trên bên phải Postman.
3. Điền biến `demo_password` (nếu dùng luồng đăng nhập mẫu) rồi chạy thử thư mục `01. Health Check` trước khi chạy các API nghiệp vụ.

## Đưa tài liệu môn học vào dự án
1. Chép tài liệu gốc (`.docx`, `.pptx`, `.html`, `.txt`, `.csv`, `.json`, `.pdf`, ảnh...) vào thư mục `docs/nguon/`.
2. Chạy lệnh chuyển đổi sang Markdown gọn nhẹ trong `docs/md/`:
   ```powershell
   python scripts/convert_docs.py
   ```
   (Thêm `--force` nếu muốn tạo lại toàn bộ file `.md`; hỗ trợ sẵn `.docx`, `.pptx`, `.html`, `.txt`, `.csv`, `.json`, `.yaml`; file ảnh sẽ được bỏ qua để đọc trực tiếp, còn `.pdf` cần cài thêm `pip install pypdf` nếu muốn tách chữ tự động hoặc để trợ lý đọc trực tiếp file PDF.)
