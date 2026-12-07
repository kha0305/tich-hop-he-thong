<!-- Nguồn trong zip: docs/requirements/01-phan-tich-yeu-cau.md -->

# Phân tích yêu cầu — Case Study 02: Tích hợp hệ thống bán lẻ đa kênh

## 1. Thực trạng
Công ty đang vận hành 5 hệ thống độc lập, kết nối point-to-point lộn xộn:
mở thêm 1 kênh bán mới mất hơn 30 ngày, tốc độ xử lý đơn nghẽn (25 đơn/giờ).

| Hệ thống | Nghiệp vụ |
|---|---|
| CRM | Quản lý thông tin khách hàng và điểm thưởng |
| WMS | Quản lý kho trung tâm và tồn kho |
| POS | Bán hàng tại cửa hàng bán lẻ |
| TMS | Quản lý giao hàng và đơn vị vận chuyển |
| E-commerce | Website bán hàng online từng chi nhánh |

## 2. Mục tiêu
Xây dựng **Nền tảng Tích hợp Thống nhất** giúp: kết nối thời gian thực giữa
kênh bán – WMS – TMS – CRM; tự động xử lý đơn và đồng bộ tồn kho; tích hợp AI
hỗ trợ tự động hóa; chi phí hạ tầng 0đ (open source).

## 3. Mô hình tích hợp
**Tích hợp Thể hiện (Presentation Integration) + Tích hợp Chức năng (Functional Integration)**:
- Lớp API Gateway, Experience API, Process API, System API che giấu hệ thống cũ.
- Luồng đồng bộ cho tra cứu tồn kho thời gian thực.
- Luồng bất đồng bộ (sự kiện) cho xử lý đơn hàng, chống nghẽn.

## 4. Yêu cầu chức năng
- F1: Tạo đơn hàng qua một địa chỉ Gateway duy nhất (kênh POS/E-commerce/Mobile).
- F2: Kiểm tra tồn kho đồng bộ trước khi nhận đơn; hết hàng từ chối ngay (409).
- F3: Đơn hợp lệ được tiếp nhận ngay (202), xử lý nền qua sự kiện.
- F4: Trừ tồn kho WMS, cộng điểm CRM, tạo vận đơn TMS một cách độc lập.
- F5: Chống xử lý trùng khi sự kiện bị gửi lại (idempotency).
- F6: Message lỗi được thử lại có giới hạn rồi đưa vào Dead Letter Queue.
- F7: Theo vết một đơn hàng xuyên suốt các service bằng correlation ID.
- F8: Thu hồi điểm/hủy vận đơn khi đơn thất bại (saga compensation).

## 5. Yêu cầu phi chức năng
- NF1: Không bán vượt tồn kho kể cả khi nhiều đơn đồng thời.
- NF2: Gateway giới hạn 100 request/phút/IP (vượt → 429).
- NF3: Queue/message durable, chống mất message khi broker khởi động lại.
- NF4: Mọi API có endpoint `/health`; log gồm timestamp, tên service, correlation ID.
- NF5: Mỗi System API sở hữu database riêng (mức logic), không đọc chéo bảng nội bộ.

## 6. Phạm vi
Trong phạm vi: 5 hệ thống trên, luồng tạo đơn, các yêu cầu F1–F8/NF1–NF5.
Ngoài phạm vi: thanh toán thật, đồng bộ danh mục theo lô, dashboard CEO
(thuộc Case Study 04).
