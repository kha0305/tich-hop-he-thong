<!-- Nguồn: Case Study for System Integration.docx -->

CASE STUDY:

TÍCH HỢP HỆ THỐNG BÁN LẺ ĐA KÊNH

(OMNICHANNEL RETAIL INTEGRATION)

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

Mục tiêu: Nhóm phát triển (mỗi nhóm sinh viên) cần xây dựng một Nền tảng Tích hợp Thống nhất (Unified Integration Platform) giúp:

Kết nối thời gian thực giữa Sales Channels, WMS, TMS và CRM.

Tự động hóa xử lý đơn hàng và đồng bộ tồn kho.

Tích hợp AI để tự động hóa kiểm thử, ánh xạ dữ liệu (Data Mapping) và phân tích log lỗi (AIOps đơn giản).

-     Chi phí hạ tầng: 0 VNĐ (sử dụng hoàn toàn Open Source & Free Tier/Local tools).

2. CHUẨN BỊ MÔI TRƯỜNG & CORE TECH STACK (ĐÃ TỐI ƯU HÓA)

Để tránh quá tải, dự án thống nhất danh mục công nghệ cốt lõi (dễ cài đặt, chạy mượt trên máy cá nhân):

API Gateway: Kong Gateway (Open Source) hoặc Ocelot (.NET) / Spring Cloud Gateway / Express Gateway.

Message Broker (bất đồng bộ): RabbitMQ hoặc Apache Kafka (chạy qua Docker).

Integration Middleware (Không dùng MuleSoft vì khá tốn chi phí và kinh nghiệm về chuyên sâu về DevOps):

Sử dụng Node.js (NestJS/Express) hoặc Java (Spring Boot) hoặc Python (FastAPI) để tự viết Integration Service (ESB Light / Orchestrator).

Hỗ trợ Transformation (JSON-to-JSON, XML-to-JSON) và Routing.

Giả lập Legacy Systems (thay thế SAP ERP): Viết các Mock Services (REST/gRPC) bằng JSON-Server, Prism, hoặc WireMock.

Containerization: Docker & Docker Compose (Bỏ qua Kubernetes nặng nề, chỉ cần 1 file docker-compose.yml để nhấc toàn bộ hệ thống lên).

AI Tooling (Local / Free Tier): OpenAI API (GPT-4o mini - chi phí cực rẻ/free credits) hoặc Ollama (chạy Llama 3 / Phi-3 local trên máy) + LangChain / Python Script.

3. NỘI DUNG THỰC HIỆN VÀ HƯỚNG DẪN CHI TIẾT

CASE STUDY 1: VÒNG ĐỜI HỆ THỐNG TÍCH HỢP – 3 tuần

Phân tích thực trạng của công ty

Nhiệm vụ của sinh viên:

Vẽ sơ đồ kiến trúc hiện tại (Point-to-Point) để chỉ ra các điểm nghẽn (Bottlenecks) và rủi ro.

Lập tài liệu Project Proposal đề xuất giải pháp tích hợp.

Hướng dẫn chi tiết cho sinh viên:

Sử dụng công cụ: Vẽ sơ đồ bằng Draw.io hoặc Mermaid.js

Sử dụng AI: Nhập prompt vào ChatGPT/Claude nhờ gợi ý khung tài liệu Proposal (Ví dụ: "Tôi đang làm proposal tích hợp hệ thống bán lẻ từ Point-to-Point sang Event-Driven, hãy gợi ý cấu trúc các mục chính...").

Thiết kế Kiến trúc Mục tiêu (Target Architecture)

Sinh viên kết hợp 3 mô hình kiến trúc chuẩn:

API-led Connectivity (3 tầng):

System APIs: Bọc dữ liệu thô từ CRM, WMS, TMS, POS.

Process APIs: Đảm nhận logic nghiệp vụ (ví dụ: Xử lý Đơn hàng = Kiểm tra tồn kho + Tạo đơn + Trừ điểm).

Experience APIs: Cung cấp dữ liệu đã tối ưu cho Web/Mobile App.

Event-Driven Architecture (EDA): Dùng RabbitMQ/Kafka phát sự kiện khi có đơn hàng mới (order.created), thanh toán thành công (payment.completed).

Global API Gateway: Làm cửa ngõ tập trung bảo mật, định tuyến (Routing) và Rate Limiting.

Hướng dẫn chi tiết cho sinh viên:

Vẽ sơ đồ kiến trúc tổng thể (System Architecture Diagram) thể hiện rõ luồng đi của dữ liệu từ Client  API Gateway  Integration Layer / Event Broker  Target Services (CRM, WMS, TMS).

CASE STUDY 2: LỰA CHỌN MÔ HÌNH VÀ CÔNG NGHỆ TÍCH HỢP -  3 tuần

Các mô hình tích hợp được lựa chọn

- Tích hợp thể hiện

- Tích hợp dữ liệu

- Tích hợp chức năng

Sinh viên chọn Tích hợp Dữ liệu (Data Integration) và Tích hợp Chức năng (Functional Integration) để triển khai 3 kỹ thuật cốt lõi

#### 2.1. Synchronous Integration (Tích hợp đồng bộ)

Sử dụng cho: Tra cứu tồn kho thời gian thực, xác thực người dùng.

Luồng xử lý: Client  API Gateway  Process API (Inventory Service)  System API (WMS)  Trả kết quả trực tiếp.

Hướng dẫn chi tiết:

Khai báo API bằng OpenAPI 3.0 (Swagger).

Cấu hình Rate Limiting trên API Gateway (Ví dụ: Tối đa 100 requests/phút cho mỗi Client IP) để tránh nghẽn hệ thống.

#### 2.2. Asynchronous Integration (Tích hợp bất đồng bộ)

Sử dụng cho: Luồng Xử lý đơn hàng (Order Processing Pipeline).

Luồng xử lý:

E-commerce tạo đơn hàng thành công $\rightarrow$ Gửi request tới Order Service.

Order Service xuất sự kiện order.created vào RabbitMQ/Kafka Exchange/Topic.

Các dịch vụ độc lập đăng ký (Subscribe) nhận sự kiện và xử lý song song:

Payment Service: Đợi thanh toán.

WMS Service: Giữ hàng trong kho.

Notification Service: Gửi Zalo/Email cho khách.

Hướng dẫn chi tiết:

Áp dụng pattern Dead Letter Queue (DLQ): Nếu WMS Service gặp lỗi không trừ được kho, tin nhắn sẽ được đẩy vào DLQ để xử lý lại (Retry) sau 3 lần thất bại, tránh mất dữ liệu đơn hàng.

#### 2.3. Batch Integration (Đồng bộ theo lô)

Sử dụng cho: Đồng bộ danh mục sản phẩm từ hệ thống gốc (PIM/Legacy Database) sang 15 trang Web E-commerce vào cuối ngày.

Hướng dẫn chi tiết:

Sinh viên viết một Cron Job (Cron script bằng Node.js/Python) chạy lúc 00:00.

Đọc file dữ liệu (products.csv hoặc products.json), chia nhỏ thành từng batch 100 bản ghi (batch_size: 100), đẩy dữ liệu qua REST API vào cơ sở dữ liệu các chi nhánh.

CASE STUDY 3: XÂY DỰNG HỆ THỐNG TÍCH HỢP HOÀN CHỈNH & BẢO MẬT - 3 tuần

#### 3.1. Giả lập Hệ thống Legacy (Mocking)

Hướng dẫn chi tiết:

Sinh viên KHÔNG cần cài đặt các hệ thống ERP phức tạp.

Dùng JSON-Server hoặc viết ứng dụng Express.js / FastAPI đơn giản cung cấp 3 Mock APIs:

WMS Mock API: GET /api/v1/wms/inventory/{sku}

TMS Mock API: POST /api/v1/tms/shipments

CRM Mock API: PUT /api/v1/crm/customers/{id}/points

#### 3.2. Bảo mật Hệ thống Tích hợp (Security Integration)

Hướng dẫn chi tiết:

Authentication: Sử dụng JWT (JSON Web Token). API Gateway kiểm tra Token ở HTTP Header Authorization: Bearer <token> trước khi chuyển tiếp request vào microservices bên trong.

Service-to-Service Security: Dùng API Keys đơn giản hoặc Basic Auth cho giao tiếp giữa Integration Service và các Mock Legacy System.

#### 3.3. Đóng gói và Triển khai bằng Docker Compose

Hướng dẫn chi tiết:

Tạo file docker-compose.yml duy nhất chứa tất cả các container:

Container 1: kong-gateway (hoặc ocelot-gateway)

Container 2: rabbitmq (hoặc kafka + zookeeper)

Container 3: integration-service (Node.js/Python)

Container 4, 5, 6: Các Mock-WMS, Mock-TMS, Mock-CRM

Sinh viên chỉ cần gõ lệnh docker-compose up -d là toàn bộ hệ thống tích hợp chạy thành công trên máy cục bộ.

### CASE STUDY 4: TÍCH HỢP AI TRONG HỆ THỐNG (AI-ASSISTED INTEGRATION) – 3 – 4 tuần

(Mục này sử dụng các kỹ thuật AI lightweight, dễ thực hiện bằng Script Python + OpenAI API/Ollama)

#### 4.1. AI-Assisted API Design & Data Mapping (Bắt buộc)

Ứng dụng: Tự động ánh xạ cấu trúc dữ liệu giữa hệ thống POS cũ (XML hoặc JSON không chuẩn) sang chuẩn JSON REST API mới.

Hướng dẫn chi tiết:

Sinh viên viết script Python ngắn sử dụng API của LLM (hoặc Ollama chạy local):

Input (Dữ liệu POS cũ):

JSON

{"MA_SP": "SKU123", "SOLUONG": 5, "GIABAN": 150000}

Prompt: "Convert this legacy payload into standard Canonical Data Model for Order Service."

Output (JSON mới):

JSON

{"sku": "SKU123", "quantity": 5, "unitPrice": 150000}

#### 4.2. AI-Assisted Integration Testing & Incident Analysis (Lựa chọn lấy điểm cao)

Ứng dụng 1 (Test Generation): Đưa file OpenAPI Swagger vào Prompt  AI tự động sinh ra tập file test cases bằng Postman Collection hoặc PyTest.

Ứng dụng 2 (AIOps Assistant đơn giản):

Thay vì dùng AWS Bedrock/CloudWatch, sinh viên viết 1 script đọc file log error.log từ Docker Container.

Script gửi 20 dòng log gần nhất cho LLM để phân tích nguyên nhân lỗi (Ví dụ: "Lỗi do RabbitMQ bị mất kết nối" hoặc "Lỗi do Mock WMS bị Timeout") và gợi ý cách khắc phục

4. BỘ KỊCH BẢN KIỂM THỬ (TEST SCENARIOS)

(Mỗi kịch bản hoàn thành đúng yêu cầu được tính 2.0 / 10.0 điểm tổng đồ án)

### Scenario 1: Đặt hàng thành công từ Website (Đồng bộ + Bất đồng bộ) - 2.0 điểm

Quy trình:

Client gửi POST /api/v1/orders qua API Gateway.

Integration Layer gọi Synchronous API sang Mock WMS kiểm tra tồn kho.

Nếu còn hàng  Đẩy sự kiện order.created vào RabbitMQ.

Consumer nhận event  Tự động gọi Mock TMS để tạo đơn vận chuyển.

Tiêu chí đạt: Đơn hàng được xử lý, dữ liệu xuất hiện đầy đủ ở Log của TMS và RabbitMQ Management Dashboard.

### Scenario 2: Tra cứu Tồn kho Real-time có Rate Limiting - 2.0 điểm

Quy trình:

Client gửi GET /api/v1/products/{id}/stock.

API Gateway thực hiện xác thực JWT và kiểm tra Rate Limit.

Trả về kết quả tồn kho trong vòng <200ms.

Tiêu chí đạt: Khi cố tình gửi liên tục 20 requests/giây từ Postman (JMeter), API Gateway phải chặn lại và trả về lỗi 429 Too Many Requests.

### Scenario 3: Xử lý Lỗi và Dead Letter Queue (Resilience) - 2.0 điểm

Quy trình:

Cố tình ngắt (Stop) container Mock TMS.

Thực hiện đặt đơn hàng mới để tạo sự kiện order.created.

Consumer không gọi được TMS  Thực hiện Retry 3 lần  Đẩy message hỏng vào Dead Letter Queue (DLQ).

Tiêu chí đạt: Hệ thống không bị sập (Crash), message lỗi được lưu an toàn trong DLQ trên RabbitMQ Interface.

### Scenario 4: Tự động hóa Data Mapping bằng AI - 2.0 điểm

Quy trình:

Chạy Script Python tích hợp LLM.

Truyền vào dữ liệu mẫu dạng XML/JSON dị biệt từ hệ thống POS cũ.

Tiêu chí đạt: Script trả về đúng định dạng JSON chuẩn đã định nghĩa sẵn cho REST API của hệ thống mới.

### Scenario 5: Đóng gói và Vận hành Docker Compose - 2.0 điểm

Quy trình:

Giảng viên thực hiện lệnh docker-compose down -v và docker-compose up --build.

Tiêu chí đạt: Tất cả các dịch vụ (Gateway, Message Broker, Integration Service, Mock Systems) khởi động thành công, tự động kết nối với nhau mà không bị lỗi cấu hình IP/Port.

5. YÊU CẦU CEO

CEO yêu cầu xây dựng một Dashboard tập trung giúp dễ dàng theo dõi, kiểm tra và giám sát các kịch bản tích hợp (Order placement, Real-time Stock Check, Rate Limiting, Dead Letter Queue, AI Data Mapping, System Health), chúng ta sẽ thiết kế một Monitoring & Testing Dashboard System (gọi tắt là SI Monitoring Dashboard).

Hướng dẫn thực hiện

PHƯƠNG ÁN TÍCH HỢP DASHBOARD VÀO HỆ THỐNG

Để Dashboard hoạt động mà không làm ảnh hưởng đến hiệu năng của luồng tích hợp chính (Main Integration Pipeline), chúng ta áp dụng các nguyên tắc:

1.Thu thập dữ liệu theo cơ chế Event/Metric-driven: Các dịch vụ xuất dữ liệu log, metric, event về cho Dashboard thu thập thay vì Dashboard đi query trực tiếp vào từng database legacy.

2. Hỗ trợ 2 chế độ (Dual-Mode):

Real-time Monitoring Mode (Giám sát thời gian thực): Hiển thị trạng thái các container, số lượng message trong RabbitMQ, tỷ lệ lỗi, và các log sự kiện.

Interactive Scenario Testing Mode (Kích hoạt & Kiểm thử Kịch bản): Cho phép CEO/Tester nhấn nút trên Dashboard để tự động kích hoạt các kịch bản (ví dụ: Nút "Test Scenario 3: Trigger DLQ Error" hoặc "Test Scenario 4: Run AI Mapping").

BỐ TRÍ CÁC THÀNH PHẦN KỸ THUẬT (TECH STACK CHO DASHBOARD)

Lưu ý:

Trực quan hóa (Visualizing): Giúp CEO (hoặc Giảng viên khi chấm điểm) không cần mở terminal phức tạp hay soi log từng container, chỉ cần mở Web Dashboard là thấy toàn bộ bức tranh tích hợp.

Dễ bảo vệ đồ án: Sinh viên có thể demo trực tiếp từng kịch bản (Scenario 1 đến 5) ngay trên giao diện Dashboard bằng các thao tác click chuột.

Chi phí 0đ & Rất nhẹ: Sinh viên có thể xây dựng Dashboard Backend bằng Express.js/FastAPI kết hợp giao diện HTML đơn giản trong vòng 2 - 3 ngày làm việc.

## BỐ TRÍ CÁC THÀNH PHẦN KỸ THUẬT (TECH STACK CHO DASHBOARD)

Để đảm bảo sinh viên dễ làm, không tốn chi phí và chạy mượt trên Docker Compose:

Frontend Dashboard (Giao diện cho CEO):

Công nghệ: React.js / Vue.js hoặc đơn giản là HTML + TailwindCSS + Chart.js (hoặc dùng Grafana nếu muốn cấu hình sẵn).

Tính năng: Hiển thị biểu đồ throughput (đơn/phút), trạng thái các Service (Up/Down), bảng tin nhắn trong Dead Letter Queue (DLQ), và bảng điểu khiển kích hoạt Kịch bản Test (Scenario Trigger).

Dashboard Backend / Test Runner (Dịch vụ thu thập & Kích hoạt):

Công nghệ: Node.js (Express) hoặc Python (FastAPI).

Nhiệm vụ:

Kết nối WebSocket/Server-Sent Events (SSE) để push dữ liệu real-time lên Dashboard.

Gọi API trực tiếp đến RabbitMQ Management API (http://localhost:15672/api) để lấy số lượng queue/message/DLQ.

Gọi API đến Docker Engine (via Docker Socket API) để kiểm tra tình trạng Healthcheck của các container (kong, rabbitmq, wms-mock, tms-mock).

Nhận lệnh bấm từ Dashboard để bắn các HTTP Request thử nghiệm (Trigger Scenarios).

## III. SƠ ĐỒ KIẾN TRÚC HỆ THỐNG TÍCH HỢP DASHBOARD

## Dưới đây là sơ đồ kiến trúc tổng thể mô tả luồng tích hợp giữa Dashboard, API Gateway, Integration Layer, Message Broker và các Mock Systems.

### TÓM TẮT LUỒNG TÍCH HỢP CHÍNH

Luồng Kiểm thử từ Dashboard: CEO Dashboard  Dashboard Backend  Phát lệnh gọi thử nghiệm tới API Gateway hoặc AI Assistant Module.

Luồng Đồng bộ (Sync - Stock Check): API Gateway  Integration Orchestrator  Mock WMS (Trả về kết quả ngay lập tức dưới 200ms).

Luồng Bất đồng bộ (Async - Order Processing): Integration Orchestrator Bắn event order.created vào RabbitMQ  Các dịch vụ Mock TMS, Mock CRM tiêu thụ event độc lập.

Luồng Xử lý Lỗi (DLQ - Scenario 3): Nếu Mock TMS bị sập  RabbitMQ retry 3 lần thất bại  Đẩy message vào Dead Letter Queue (DLQ)  Dashboard Backend đọc được chỉ số DLQ tăng lên và nhấp nháy cảnh báo màu đỏ trên giao diện CEO.

# GIẢI THÍCH CHI TIẾT CƠ CHẾ HOẠT ĐỘNG CỦA DASHBOARD THEO 5 KỊCH BẢN (SCENARIOS)

Sinh viên sẽ xây dựng các chức năng trên Dashboard tương ứng với 5 kịch bản kiểm thử:

### 1. Kiểm thử Scenario 1 (Đặt hàng thành công):

Hành động trên Dashboard: CEO bấm nút [Run Test: Create Order].

Luồng xử lý:

Dashboard Backend gửi POST /api/v1/orders qua API Gateway $\rightarrow$ Integration Service $\rightarrow$ Đẩy Event vào RabbitMQ.

Dashboard lắng nghe WebSocket và hiển thị dòng trạng thái xanh: [SUCCESS] Order #1001 created -> WMS Stock updated -> TMS Shipment created.

### 2. Kiểm thử Scenario 2 (Tra cứu Tồn kho & Rate Limiting):

Hành động trên Dashboard: CEO bấm nút [Run Test: Spam 50 Stock Requests/sec].

Luồng xử lý:

Dashboard Backend dùng script gửi dồn dập 50 requests vào endpoint kiểm tra tồn kho.

Biểu đồ trên Dashboard sẽ đổi màu: 20 requests đầu tiên báo 200 OK (Màu xanh), từ request 21 trở đi báo 429 Too Many Requests (Màu đỏ).

Kết luận hiển thị: CEO thấy ngay cơ chế Rate Limiting của API Gateway hoạt động chính xác.

### 3. Kiểm thử Scenario 3 (Xử lý lỗi & Dead Letter Queue - DLQ):

Hành động trên Dashboard: CEO bấm nút [Simulate TMS Service Down] rồi bấm [Create Order].

Luồng xử lý:

Dashboard Backend gọi Docker API để stop container Mock TMS.

Đơn hàng được tạo, RabbitMQ cố gắng gửi message sang TMS nhưng thất bại (sau 3 lần retry).

Message tự động chuyển vào Dead Letter Queue (DLQ).

Trên Dashboard, ô chỉ số DLQ Warning Counter nhấp nháy màu đỏ: ⚠️ DLQ Messages: 1. Cho phép CEO bấm nút [View DLQ Message Details] để xem nội dung đơn hàng bị nghẽn.

### 4. Kiểm thử Scenario 4 (AI Data Mapping & Transformation):

Hành động trên Dashboard: CEO dán một đoạn dữ liệu JSON/XML dị biệt của hệ thống POS cũ vào ô Text Area và bấm [AI Convert Data].

Luồng xử lý:

Dashboard gửi dữ liệu này tới AI_Service (Script Python kết nối OpenAI/Ollama).

Kết quả JSON chuẩn hóa theo Canonical Data Model được hiển thị ngay bên cạnh kèm theo thời gian xử lý (Processing Time).

### 5. Kiểm thử Scenario 5 (Tổng quan sức khỏe hệ thống - Docker Compose Health Check):

Hành động trên Dashboard: Phần System Topology / Health Grid hiển thị danh sách các Container (Kong, RabbitMQ, Integration-Node, WMS-Mock, TMS-Mock, CRM-Mock).

Trạng thái: Các icon đèn xanh [ONLINE] đại diện cho Container đang chạy. Nếu sinh viên tắt 1 container ở terminal, icon trên Dashboard sẽ tự động chuyển sang đỏ [OFFLINE] sau 3 giây.

# TÍCH HỢP DASHBOARD VÀO DỰ ÁN (docker-compose.yml)

Thêm dịch vụ dashboard vào file docker-compose.yml có sẵn của nhóm:

YAML

version: '3.8'

services:

# --- TẦNG GIÁM SÁT ---

dashboard-service:

build: ./dashboard-backend

ports:

- "3000:3000" # Giao diện CEO Dashboard truy cập tại http://localhost:3000

volumes:

- /var/run/docker.sock:/var/run/docker.sock # Cho phép backend đọc trạng thái Docker containers

environment:

- RABBITMQ_API=http://rabbitmq:15672/api

- GATEWAY_URL=http://kong-gateway:8000

depends_on:

- rabbitmq

- kong-gateway

# --- TẦNG GATEWAY & BROKER ---

kong-gateway:

image: kong:latest

ports:

- "8000:8000"

rabbitmq:

image: rabbitmq:3-management

ports:

- "5672:5672"

- "15672:15672" # RabbitMQ Management API

# --- CÁC DỊCH VỤ TÍCH HỢP & MOCK ---

integration-service:

build: ./integration-service

ports:

- "4000:4000"

mock-wms:

build: ./mock-wms

mock-tms:

build: ./mock-tms

## 6. BẢNG TỔNG HỢP CÔNG NGHỆ KHUYÊN DÙNG CHO SINH VIÊN

| Tầng Hệ Thống | Công Nghệ Lựa Chọn (Miễn phí & Nhẹ) | Cách Triển Khai |

| --- | --- | --- |

| API Gateway | Kong Gateway / Ocelot (.NET) | Chạy qua Docker |

| Message Broker | RabbitMQ (có giao diện Management Web) | Chạy qua Docker |

| Integration Service | Node.js (NestJS/Express) hoặc Python (FastAPI) | Viết code đơn giản |

| Mock Legacy Systems | JSON-Server / WireMock / Express.js | Code thuần / Config JSON |

| Database | PostgreSQL / MongoDB / Redis | Chạy qua Docker |
