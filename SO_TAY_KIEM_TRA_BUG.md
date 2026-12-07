# Sổ tay kiểm tra bug — Tích Hợp Hệ Thống

## Quy ước ghi nhận lỗi
Mỗi lỗi sau khi sửa xong và chạy test đạt phải ghi đủ 4 mục:
1. Triệu chứng (lỗi thấy sao, đầu vào nào, thông báo lỗi/kết quả sai gì).
2. Nguyên nhân gốc.
3. Vị trí đã sửa (file nào, hàm/dòng nào).
4. Cách phòng tránh lần sau.

## Danh mục 16 họ bug bắt buộc đối chiếu trước khi báo xong
1. Rò rỉ tài nguyên (luồng, file, kết nối, timer, listener).
2. Race condition.
3. Tràn RAM do đọc file lớn một lần.
4. SQL injection / chèn lệnh shell, HTML, URL.
5. IDOR (truy cập trái phép tài nguyên theo ID).
6. Vòng lặp re-render / gọi đệ quy vô hạn.
7. Lỗi không xử lý hoặc crash vì `null`/`undefined`.
8. Rò rỉ bí mật, hard-code đường dẫn, mật khẩu, khóa.
9. Sai biên (0, 1, n phần tử, mốc đúng hạn / quá hạn).
10. Tiền tệ dùng số thực dấu phẩy động (`float`).
11. Truy vấn N+1 hoặc truy vấn không phân trang (`LIMIT`).
12. Cache cũ không xóa hoặc không có TTL.
13. Múi giờ / định dạng ngày tháng (lưu UTC ISO 8601, đổi local khi hiển thị).
14. Mã hóa UTF-8 / xử lý tiếng Việt có dấu.
15. Nuốt lỗi im lặng (`catch`/`except` rỗng).
16. Ghi đồng thời bị mất dữ liệu (thiếu transaction nguyên tử / khóa lạc quan).

## Nhật ký các lỗi đã xử lý
1. **Lỗi thanh tiêu đề cố định (`sticky top-0`) che khuất nút khi cuộn trang trên CEO Dashboard**
   - **Triệu chứng:** Khi kiểm thử giao diện CEO Dashboard tại `http://localhost:3000` bằng Chrome headless, sau khi cuộn xuống bấm `btnAiConvert` rồi bấm `btnPeekDlq` ở phía trên, Selenium báo `ElementClickInterceptedException` tại tọa độ `(1277, 13)` do thanh `<header>` đè lên nút.
   - **Nguyên nhân gốc:** Thẻ `<header>` dùng class `sticky top-0 z-20` mà không có `scroll-padding-top` tương ứng, khiến thao tác cuộn ngược lên đưa phần tử đích nằm ngay dưới thanh tiêu đề cố định.
   - **Vị trí đã sửa:** [index.html](file:///D:/Do-an/Tich%20Hop%20He%20Thong/src/dashboard-service/app/static/index.html#L11) — bỏ `sticky top-0 z-20 backdrop-blur` khỏi `<header>`.
   - **Cách phòng tránh lần sau:** Không đặt `sticky` cho header khi trang có nhiều vùng cuộn/modal, hoặc luôn khai báo `scroll-pt-*` lớn hơn chiều cao header và chạy kiểm thử click thật sau khi cuộn trên trình duyệt.
2. **Lỗi 404 `/favicon.ico` trên console trình duyệt tại CEO Dashboard**
   - **Triệu chứng:** Chrome console báo `Failed to load resource: the server responded with a status of 404 (Not Found)` cho `http://localhost:3000/favicon.ico`.
   - **Nguyên nhân gốc:** Trang `index.html` chưa khai báo thẻ `<link rel="icon">` và FastAPI chưa phục vụ `/favicon.ico`.
   - **Vị trí đã sửa:** [index.html](file:///D:/Do-an/Tich%20Hop%20He%20Thong/src/dashboard-service/app/static/index.html#L7) — thêm `<link rel="icon" href="data:," />`.
   - **Cách phòng tránh lần sau:** Luôn khai báo icon rỗng hoặc file favicon hợp lệ ngay khi tạo HTML template và kiểm tra log `SEVERE` trên trình duyệt thật trước khi bàn giao.
3. **Lỗi `ai-service` luôn rơi về `fallback` dù đã có `GEMINI_API_KEY`**
   - **Triệu chứng:** Khi đặt `GEMINI_API_KEY` vào `.env` và gọi `POST /api/v1/ai/map-pos`, kết quả vẫn trả `mapping_source: "fallback"` với `warnings: []`.
   - **Nguyên nhân gốc:** Model mặc định `gemini-2.0-flash` bị Gemini API trả `404` (đã ngưng hỗ trợ) và `_call_gemini` trả `None` im lặng khi `status_code != 200` thay vì ném ngoại lệ ghi vào `warnings`.
   - **Vị trí đã sửa:** [mapper.py](file:///D:/Do-an/Tich%20Hop%20He%20Thong/src/ai-service/app/mapper.py#L30), [testgen.py](file:///D:/Do-an/Tich%20Hop%20He%20Thong/scripts/aiops/testgen.py#L14), [aiops.py](file:///D:/Do-an/Tich%20Hop%20He%20Thong/scripts/aiops/aiops.py#L12), [clients.py](file:///D:/Do-an/Tich%20Hop%20He%20Thong/src/dashboard-service/app/clients.py#L219) và [kong.yml.template](file:///D:/Do-an/Tich%20Hop%20He%20Thong/infra/kong/kong.yml.template#L64-L68) — đổi model mặc định sang `gemini-3-flash-preview` (cho phép ghi đè qua `GEMINI_MODEL`), tăng timeout và ném `RuntimeError` khi HTTP != 200.
   - **Cách phòng tránh lần sau:** Không nuốt lỗi HTTP != 200 im lặng (họ bug 15) và kiểm tra thực tế danh sách model còn hoạt động với API key thật.
4. **Lỗi unit test fallback gọi nhầm Gemini thật từ `.env`**
   - **Triệu chứng:** `test_aiops_testgen_and_log_diagnosis_fallback` fail `AssertionError: 'gemini' != 'rule-fallback'` sau khi `.env` được điền `GEMINI_API_KEY`.
   - **Nguyên nhân gốc:** Hàm `_load_env_key` kiểm tra `if os.environ.get(key):` nên khi unit test gán `GEMINI_API_KEY=""`, biểu thức vẫn coi là rỗng và đọc tiếp file `.env` trên đĩa.
   - **Vị trí đã sửa:** [testgen.py](file:///D:/Do-an/Tich%20Hop%20He%20Thong/scripts/aiops/testgen.py#L18-L19) và [aiops.py](file:///D:/Do-an/Tich%20Hop%20He%20Thong/scripts/aiops/aiops.py#L24-L25) — đổi sang `if key in os.environ:`.
   - **Cách phòng tránh lần sau:** Phân biệt rõ biến môi trường được gán rỗng có chủ đích (`key in os.environ`) với biến chưa khai báo trước khi đọc file `.env`.
