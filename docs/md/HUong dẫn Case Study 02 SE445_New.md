<!-- Nguồn: HUong dẫn Case Study 02 SE445_New.docx -->

1. BỐI CẢNH

1.1. Quy mô doanh nghiệp

Công ty ABC Retail là tập đoàn bán lẻ tại Việt Nam với 15 chi nhánh, hơn 250 cửa hàng bán lẻ và 15 website thương mại điện tử (E-commerce)

1.2. Hệ thống hiện tại (Legacy Systems)

Công ty đang vận hành 5 hệ thống độc lập:

CRM (Customer Relationship Management): Quản lý thông tin khách hàng và điểm thưởng.

WMS (Warehouse Management System): Quản lý kho trung tâm và tồn kho.

POS (Point of Sale): Hệ thống bán hàng tại các cửa hàng bán lẻ.

TMS (Transportation Management System): Quản lý giao hàng và đơn vị vận chuyển.

E-commerce Stores: Các trang web bán hàng online ở từng chi nhánh.

1.3. Thực trạng & Mục tiêu

Thực trạng: Kết nối dạng Point-to-Point lộn xộn, mất hơn 30 ngày để mở thêm 1 kênh bán hàng mới, tốc độ xử lý đơn hàng bị nghẽn (chỉ đạt 25 đơn/giờ).

Giám đốc điều hành (CEO) của công ty muốn:

Tạo một nền tảng tích hợp thống nhất, có khả năng mở rộng để kết nối tất cả các hệ thống

Tích hợp theo thời gian thực giữa các kênh bán hàng và hệ thống hậu cần

Tích hợp AI để tự động hóa và tối ưu hóa quy trình

Giảm thời gian đưa sản phẩm/dịch vụ mới ra thị trường

Do đó, CEO đã làm việc với 1 nhóm phát triển phần mềm (trong khóa học này mỗi nhóm sinh viên đóng vai trò như là 1 nhóm phát triển phần mềm).

Giúp ông ta:

Kết nối thời gian thực giữa Sales Channels, WMS, TMS và CRM.

Tự động hóa xử lý đơn hàng và đồng bộ tồn kho.

Tích hợp AI để tự động hóa kiểm thử, ánh xạ dữ liệu (Data Mapping) và phân tích log lỗi (AIOps đơn giản).

-     Chi phí hạ tầng: 0 VNĐ (sử dụng hoàn toàn Open Source & Free Tier/Local tools).

Thực hiện kết hợp 3 mô hình kiến trúc chuẩn:

API-led Connectivity (3 tầng):

System APIs: Bọc dữ liệu thô từ CRM, WMS, TMS, POS.

Process APIs: Đảm nhận logic nghiệp vụ (ví dụ: Xử lý Đơn hàng = Kiểm tra tồn kho + Tạo đơn + Trừ điểm).

Experience APIs: Cung cấp dữ liệu đã tối ưu cho Web/Mobile App.

Event-Driven Architecture (EDA): Dùng RabbitMQ/Kafka phát sự kiện khi có đơn hàng mới (order.created), thanh toán thành công (payment.completed).

Global API Gateway: Làm cửa ngõ tập trung bảo mật, định tuyến (Routing) và Rate Limiting.

Với tư cách là chuyên gia trong lĩnh vực này, bạn hay hướng dẫn cho chúng tôi, trước hết là giai đoạn 1: Cụ thể giai đoạn này như sau

Giai đoạn 1:

Vẽ sơ đồ kiến trúc tổng thể (System Architecture Diagram) thể hiện rõ luồng đi của dữ liệu từ Client  API Gateway  Integration Layer / Event Broker  Target Services (CRM, WMS, TMS).

Cài đặt hệ thống theo kiến trúc trên ( có thể chạy được trên laptop hoặc PC)

Vận hành để kiểm thử kết quả.

Các giai đoạn 2,3 và 4 chúng tôi sẽ nhờ bạn hướng dẫn sau.

Hướng dẫn thực hiện Case Sudy 02 cho sinh viên:

1. Sơ đồ Kiến trúc Tổng thể (System Architecture)

Luồng dữ liệu được chia làm 2 dạng chính: Synchronous (Đồng bộ via REST/gRPC) cho các truy vấn dữ liệu tức thì và Asynchronous (Bất đồng bộ via EDA) cho xử lý đơn hàng/đồng bộ sự kiện.

Luồng dữ liệu xử lý đơn hàng điển hình (Order Flow):

Client gửi request tạo đơn hàng đến API Gateway.

API Gateway xác thực, áp dụng Rate Limiting và routing tới Experience API.

Experience API chuyển tiếp tới Process API (Order Process Service).

Order Process Service kiểm tra tồn kho nhanh qua WMS System API (Synchronous).

Nếu đủ hàng, Order Process Service publish sự kiện order.created vào RabbitMQ/Kafka (Asynchronous) và trả về response 202 Accepted ngay cho Client (giúp giải quyết nghẽn lệnh).

RabbitMQ điều phối sự kiện đến các Consumer:

WMS System API: Giảm trừ tồn kho kho trung tâm.

CRM System API: Tích điểm khách hàng.

TMS System API: Tạo vận đơn giao hàng.

[Clients: POS / E-commerce / Mobile] │ / (HTTP/HTTPS)

Hình 1. Kiến trúc cho hệ thống tích hợp

2. Stack Công nghệ đề xuất (Local / 0 VNĐ)

3. Cài đặt Hệ thống trên Local

Tạo file docker-compose.yml duy nhất để dựng toàn bộ hạ tầng bên dưới.

YAML

version: '3.8'

services:

# --- EVENT BROKER ---

rabbitmq:

image: rabbitmq:3-management

container_name: abc-rabbitmq

ports:

- "5672:5672"   # AMQP Protocol

- "15672:15672" # Management UI

environment:

RABBITMQ_DEFAULT_USER: guest

RABBITMQ_DEFAULT_PASS: guest

# --- DATABASES ---

crm-db:

image: postgres:15-alpine

container_name: abc-crm-db

environment:

POSTGRES_DB: crm_db

POSTGRES_USER: postgres

POSTGRES_PASSWORD: postgrespassword

ports:

- "5431:5432"

wms-db:

image: postgres:15-alpine

container_name: abc-wms-db

environment:

POSTGRES_DB: wms_db

POSTGRES_USER: postgres

POSTGRES_PASSWORD: postgrespassword

ports:

- "5432:5432"

# --- API GATEWAY ---

api-gateway:

image: nginx:alpine

container_name: abc-gateway

ports:

- "8000:80"

volumes:

- ./gateway/nginx.conf:/etc/nginx/nginx.conf:ro

Cấu hình Nginx làm API Gateway đơn giản (gateway/nginx.conf):

events { worker_connections 1024; }

http {

upstream experience_api {

server host.docker.internal:3000; # Node.js Exp API

}

server {

listen 80;

location /api/v1/orders {

proxy_pass http://experience_api;

proxy_set_header Host $host;

# Giới hạn Rate Limit đơn giản

}

}

}

Kịch bản Vận hành & Kiểm thử (Testing Workflow)

Để chứng minh hệ thống hoạt động đúng theo kiến trúc 3 tầng và EDA, nhóm thực hiện kịch bản kiểm thử End-to-End:

#### Bước 1: Khởi tạo hạ tầng

Chạy lệnh bên dưới tại thư mục project:

Bash

docker-compose up -d

Bảng điều khiển RabbitMQ: Truy cập http://localhost:15672 (User/Pass: guest/guest).

#### Bước 2: Tạo Exchange và Queues trên RabbitMQ

Tạo Exchange kiểu topic tên là amq.topic hoặc abc.orders.

Tạo các Queue:

q.wms.inventory-update (binding key: order.created)

q.crm.points-add (binding key: order.created)

q.tms.shipment-create (binding key: order.created)

#### Bước 3: Giả lập gửi đơn hàng qua API Gateway

Sử dụng Postman hoặc cURL gửi HTTP POST Request:

URL: HTTP POST http://localhost:8000/api/v1/orders

Header: Content-Type: application/json

Body:

JSON

{

"order_id": "ORD-2026-001",

"customer_id": "CUST-8899",

"store_id": "STORE-015",

"items": [

{ "sku": "SKU-ITEM-A", "quantity": 2, "price": 150000 }

],

"total_amount": 300000,

"payment_status": "PAID"

}

#### Bước 4: Kiểm tra kết quả vận hành (Verification)

Phản hồi tức thì (Throughput Test): API trả về status 202 Accepted cùng order_id trong thời gian $< 50ms$ (không phải chờ WMS/TMS/CRM xử lý xong mới trả về).

Kiểm tra Event Queue: Vào http://localhost:15672, truy cập mục Queues, quan sát các message được đẩy vào 3 queue (q.wms, q.crm, q.tms) đồng thời.

Kiểm tra Consumer Data:

Kiểm tra DB của WMS: Số lượng SKU-ITEM-A giảm đi 2.

Kiểm tra DB của CRM: Khách hàng CUST-8899 được cộng thêm điểm thưởng tương ứng 300,000 VNĐ.

Kiểm tra DB của TMS: Xuất hiện 1 vận đơn mới trạng thái PENDING_PICKUP.

### Mẹo nhỏ cho Nhóm Sinh viên khi Báo cáo Phase 1

Minh họa sự khác biệt: Nhấn mạnh việc decoupled (tách rời) giúp hệ thống không bị nghẽn ở mức 25 đơn/giờ như legacy system. Nếu TMS bị gián đoạn, tin nhắn vẫn nằm an toàn trong Queue của RabbitMQ và sẽ xử lý lại khi TMS khôi phục.

Chuẩn bị sẵn môi trường: Dùng Postman Collection export sẵn kèm file docker-compose.yml để khi demo thầy chỉ cần gõ 1 lệnh là toàn bộ dàn Microservices + Gateway + Message Broker đều chạy mượt mà.

Hướng dẫn thực hiện Case Sudy 03 cho sinh viên:

| STT | Tầng kiến trúc | Công nghệ sử dụng | Lý do lựa chọn và vai trò |

| --- | --- | --- | --- |

| 1 | Containerization | Docker & Docker Compose | Đóng gói toàn bộ hệ thống chạy 1-click trên Laptop/PC. |

| 2 | API Gateway | Kong Community / Nginx | Quản lý endpoint tập trung, CORS, Rate Limit (VD: 100 req/min). |

| 3 | vent Broker | RabbitMQ | Nhẹ, dễ cài đặt trên Local, hỗ trợ Pub/Sub (Topic Exchange) rất tốt cho EDA. |

| 4 | System/Process/Exp APIs | Node.js (NestJS/Express) hoặc Go / Python (FastAPI) | Khởi tạo nhanh REST Microservices nhẹ. |

| 5 | Database | PostgreSQL / SQLite | Mỗi System API sở hữu 1 DB riêng biệt (Database per Service pattern). |
