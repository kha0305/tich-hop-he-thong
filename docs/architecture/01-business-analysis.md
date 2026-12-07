# Phân tích nghiệp vụ 5 hệ thống — ABC Retail (Case Study 02)

## 1. Bối cảnh doanh nghiệp và bài toán tích hợp
Công ty bán lẻ **ABC Retail** đang vận hành trên quy mô lớn tại Việt Nam gồm:
- **15 chi nhánh** khu vực.
- **Hơn 250 cửa hàng bán lẻ** vật lý.
- **15 website thương mại điện tử (E-commerce)** phục vụ bán hàng trực tuyến theo từng chi nhánh.

Trong bối cảnh bán lẻ đa kênh (Omnichannel), khách hàng có thể xem hàng trên website, mua tại cửa hàng hoặc đặt giao tận nhà. Điều này đòi hỏi dữ liệu tồn kho, đơn hàng, điểm thưởng và vận chuyển phải liên thông theo thời gian thực hoặc gần thời gian thực giữa 5 hệ thống độc lập.

---

## 2. Phân tích nghiệp vụ 5 hệ thống hiện hữu

| Hệ thống | Vai trò nghiệp vụ chính | Dữ liệu sở hữu (Data Ownership) | Nhu cầu trao đổi dữ liệu | Vấn đề nếu đứng độc lập |
| --- | --- | --- | --- | --- |
| **CRM** (Customer Relationship Management) | Quản lý hồ sơ khách hàng, hạng thành viên và tích/trừ điểm thưởng | Khách hàng (`customer_id`), số dư điểm thưởng (`points_balance`), lịch sử giao dịch điểm | Nhận thông báo khi đơn hàng thanh toán thành công để cộng điểm theo `total_amount` | Không cập nhật điểm kịp khi khách mua từ E-commerce hoặc POS; sai lệch quyền lợi |
| **WMS** (Warehouse Management System) | Quản lý kho trung tâm, định mức tồn kho theo SKU, giữ hàng và trừ kho | Danh mục tồn kho (`sku`, `stock_quantity`, `reserved_quantity`), lịch sử xuất nhập | Trả kết quả tra cứu tồn kho tức thì (`< 200ms`); trừ kho khi có đơn hàng mới | Bán vượt tồn kho (overselling) do nhiều kênh không thấy số liệu kho cập nhật |
| **POS** (Point of Sale) | Ghi nhận giao dịch bán lẻ trực tiếp tại hơn 250 cửa hàng | Hóa đơn tại quầy, payload bán hàng định dạng cũ (`MA_SP`, `SOLUONG`, `GIABAN` hoặc XML) | Gửi đơn hàng phát sinh tại quầy và đồng bộ trừ tồn kho trung tâm | Dữ liệu dị biệt không khớp chuẩn JSON REST mới; kết nối thủ công mất nhiều thời gian |
| **TMS** (Transportation Management System) | Quản lý giao hàng, phân công đơn vị vận chuyển, theo dõi trạng thái vận đơn | Vận đơn (`shipment_id`), mã đơn (`order_id`), địa chỉ giao, trạng thái (`PENDING_PICKUP`) | Nhận lệnh tạo vận đơn ngay khi đơn hàng hợp lệ được xác nhận | Khi TMS bảo trì hoặc chậm, quy trình đặt hàng bị treo hoặc thất thoát lệnh giao |
| **E-commerce Stores** (15 Website) | Tiếp nhận đơn hàng online và hiển thị danh mục sản phẩm/giá bán cho từng chi nhánh | Giỏ hàng, đơn hàng trực tuyến, bản sao danh mục sản phẩm hiển thị | Tra cứu tồn kho real-time; gửi đơn đặt hàng; nhận đồng bộ danh mục sản phẩm cuối ngày | Mỗi website phải tự kết nối riêng tới WMS/CRM/TMS, mất > 30 ngày để mở thêm kênh mới |

---

## 3. Phân tích hiện trạng Point-to-Point và các điểm nghẽn

### 3.1. Sơ đồ kiến trúc Point-to-Point hiện tại
```mermaid
flowchart LR
    WEB["15 Website E-commerce"] -->|Kết nối trực tiếp| WMS["WMS - Kho trung tâm"]
    WEB -->|Kết nối trực tiếp| CRM["CRM - Điểm thưởng"]
    WEB -->|Kết nối trực tiếp| TMS["TMS - Vận chuyển"]
    POS["250+ Máy POS cửa hàng"] -->|Định dạng cũ XML/JSON| WMS
    POS -->|Định dạng cũ| CRM
    POS -->|Định dạng cũ| TMS
    WMS <-->|Đồng bộ thủ công| CRM
    WMS <-->|Đồng bộ thủ công| TMS
```

### 3.2. Các điểm nghẽn và rủi ro cốt lõi
1. **Độ phức tạp tăng theo cấp số nhân `O(N x M)`:** Với 15 website và 250+ cửa hàng kết nối thẳng vào WMS, CRM, TMS, chỉ cần một hệ thống đổi cấu trúc API hoặc thêm 1 kênh bán hàng mới là phải sửa hàng loạt đầu nối, dẫn tới tốn **hơn 30 ngày** để ra mắt kênh mới.
2. **Nghẽn cổ chai xử lý đơn hàng (25 đơn/giờ):** Khi đặt hàng theo kiểu đồng bộ nối tiếp (chờ kho kiểm tra -> chờ trừ kho -> chờ cộng điểm CRM -> chờ tạo vận đơn TMS), thời gian phản hồi cộng dồn kéo dài; chỉ cần một hệ thống chậm là toàn bộ luồng đặt hàng bị tắc.
3. **Điểm lỗi đơn (Single Point of Failure) và mất dữ liệu:** Khi TMS hoặc CRM tạm ngưng hoạt động, yêu cầu đặt hàng thất bại hoàn toàn hoặc giao dịch chỉ xong một nửa (đã trừ kho nhưng chưa tạo vận đơn).
4. **Dữ liệu không đồng nhất (Schema Drift):** Hệ thống POS cũ dùng tên trường tiếng Việt viết tắt/không chuẩn (`MA_SP`, `SOLUONG`, `GIABAN`, XML) trong khi các kênh mới dùng JSON REST chuẩn, gây tốn công viết bộ chuyển đổi thủ công cho từng điểm bán.
5. **Thiếu kiểm soát tập trung và bảo mật rời rạc:** Không có API Gateway thống nhất nên không áp dụng được Rate Limiting chống quá tải hay xác thực JWT đồng bộ; không có Dashboard tập trung để CEO theo dõi tình trạng từng kết nối.

---

## 4. Ma trận luồng nghiệp vụ cần tích hợp

| Mã luồng | Tên nghiệp vụ | Hệ thống nguồn | Hệ thống đích | Tính chất thời gian | Phương thức tích hợp đề xuất |
| --- | --- | --- | --- | --- | --- |
| **FLOW-01** | Tra cứu tồn kho sản phẩm | E-commerce / POS | WMS | Tức thì (`< 200ms`) | Đồng bộ (Synchronous REST qua Kong Gateway + Rate Limit) |
| **FLOW-02** | Đặt hàng và xử lý hậu cần | E-commerce / POS | Order Service -> WMS, CRM, TMS | Tiếp nhận `< 50ms`, xử lý nền song song | Bất đồng bộ (Event-Driven qua RabbitMQ + Retry 3x + DLQ) |
| **FLOW-03** | Đồng bộ danh mục sản phẩm cuối ngày | PIM / Legacy DB | 15 Website E-commerce | Định kỳ 00:00 hằng ngày | Theo lô (Batch Integration, `batch_size = 100`) |
| **FLOW-04** | Chuẩn hóa dữ liệu POS cũ | POS Legacy | Order Canonical Model | Theo yêu cầu chuyển đổi | AI Data Mapping (Gemini API + fallback nội bộ) |
| **FLOW-05** | Giám sát vận hành và kiểm thử kịch bản | Toàn bộ containers, RabbitMQ | CEO Monitoring Dashboard | Thời gian thực (SSE/WebSocket) | Event/Metric-driven Collection |

---

## 5. Ranh giới trách nhiệm khi chuyển sang kiến trúc mới
- **Hệ thống lõi (WMS, CRM, TMS)** chỉ giữ đúng nghiệp vụ chuyên môn và dữ liệu của mình, được bọc bằng **System APIs** và bảo vệ bằng **API Key**.
- **Tầng Integration Middleware (Process & Experience APIs)** đảm nhận điều phối luồng đơn hàng, kiểm tra tồn kho, phát sự kiện, chuyển đổi dữ liệu (Transformation) và đồng bộ batch.
- **Kong API Gateway** làm cửa ngõ duy nhất kiểm tra **JWT** và **Rate Limiting**, giúp thêm một kênh bán hàng mới chỉ cần cấp token và cấu hình client gọi vào bộ API chuẩn sẵn có.
