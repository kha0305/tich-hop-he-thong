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
- Chưa có lỗi nào được ghi nhận.
