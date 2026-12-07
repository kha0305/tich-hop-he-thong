<!-- Nguồn trong zip: services/ai-service/README.md -->

# AI Data Mapping (Case Study 04)

Chuyển dữ liệu POS cũ (JSON/XML dị biệt) sang mô hình chuẩn
(Canonical Data Model) của REST API mới.

Ví dụ đầu vào (theo tài liệu hướng dẫn):

```json
{"MA_SP": "SKU123", "SOLUONG": 5, "GIABAN": 150000}
```

Đầu ra chuẩn:

```json
{"sku": "SKU123", "quantity": 5, "unitPrice": 150000}
```

## Cách hoạt động

Service có 2 chế độ, chọn tự động theo biến môi trường:

1. **Chế độ LLM (khi đã cấu hình):** gửi dữ liệu cũ cho LLM kèm mô tả
   mô hình chuẩn, lấy JSON trả về rồi kiểm tra lại bằng schema. Nếu LLM
   trả kết quả sai hoặc không trả lời, service tự dùng bảng ánh xạ và
   ghi rõ điều đó trong trường `warnings`.
2. **Chế độ bảng ánh xạ (mặc định, không cần key):** ánh xạ tên trường
   theo bảng ở `GET /mapping`, hiểu dấu phân cách hàng nghìn kiểu Việt Nam
   ("150.000" thành 150000), đọc được XML phẳng 1 cấp.

Mọi kết quả, dù từ LLM hay từ bảng, đều phải qua bước kiểm tra schema:
thiếu `sku`, `quantity` không phải số nguyên dương, hoặc `unitPrice` âm
thì trả lỗi 422 kèm danh sách lỗi. Đây là bước sinh viên xác minh đầu ra
của AI theo yêu cầu ở tài liệu hướng dẫn (mục 6).

## API

| Endpoint | Mô tả |
|---|---|
| `GET /health` | Kiểm tra service còn sống, xem đang chạy chế độ nào |
| `GET /mapping` | Bảng ánh xạ và mô hình chuẩn (để giảng viên đối chiếu) |
| `POST /convert` | Chuyển đổi 1 bản ghi. Body: `{"input": "..."}` với input là object JSON, chuỗi JSON hoặc chuỗi XML |

## Cách chạy

Cùng Docker Compose với cả hệ thống (service `ai-service`, cổng 3005):

```powershell
cd infra
docker compose up -d --build
```

Chạy riêng trên máy host:

```powershell
cd services\ai-service
copy .env.example .env
npm install
npm start
```

Thử nhanh bằng curl (chế độ bảng ánh xạ):

```powershell
curl -X POST http://localhost:3005/convert -H "Content-Type: application/json" -d "{\"input\": {\"MA_SP\": \"SKU123\", \"SOLUONG\": 5, \"GIABAN\": 150000}}"
```

Dashboard gọi service này ở nút "AI chuyển đổi" (kịch bản 4).

## Bật chế độ LLM

Cách 1 — Ollama chạy local (miễn phí, không cần key):

1. Cài Ollama tại https://ollama.com, rồi chạy `ollama pull llama3.2`.
2. Trong file `infra/.env`, thêm dòng:
   `OLLAMA_URL=http://host.docker.internal:11434`
3. Chạy lại `docker compose up -d --build`.

Cách 2 — API tương thích OpenAI (cần key, tính phí theo mức dùng):

1. Trong file `infra/.env`, thêm dòng `LLM_API_KEY=<key của bạn>`.
2. Muốn dùng API khác OpenAI thì thêm `LLM_API_URL` và `LLM_MODEL`.
3. Chạy lại `docker compose up -d --build`.

Không bao giờ commit key thật vào mã nguồn. Nếu cả 2 cách đều không cấu
hình, service chạy bằng bảng ánh xạ và vẫn demo được bình thường.

## Tiêu chí đánh giá (để ghi vào báo cáo)

| Ca | Đầu vào | Kết quả mong đợi |
|---|---|---|
| 1 | JSON mẫu ở `samples/pos-json-1.json` | Ra đúng `{"sku": "SKU123", "quantity": 5, "unitPrice": 150000}` |
| 2 | XML mẫu ở `samples/pos-xml-1.xml` | Ra đúng kết quả như ca 1 |
| 3 | JSON mẫu ở `samples/pos-json-2.json` | Ra đúng sku, quantity 2, unitPrice 150000, productName "Ao thun nam", kèm cảnh báo trường MA_KHO không ánh xạ được |
| 4 | JSON thiếu SOLUONG | Trả lỗi 422, ghi rõ thiếu trường quantity |
| 5 | Bật Ollama rồi chạy lại ca 1 | Kết quả đúng như ca 1, trường `engine` ghi `llm` |

## Giới hạn

- XML chỉ hỗ trợ dạng phẳng 1 cấp thẻ con, không đọc được XML lồng nhau.
- Bảng ánh xạ chỉ biết các tên trường liệt kê ở `GET /mapping`; trường lạ
  sẽ bị bỏ qua kèm cảnh báo, không tự đoán.
- Chế độ LLM cần Ollama hoặc key API; khi không có mạng hoặc LLM lỗi thì
  service tự về chế độ bảng ánh xạ.
- Không đưa mật khẩu, token hay dữ liệu khách hàng thật vào AI công cộng;
  chỉ dùng dữ liệu giả lập như các file mẫu.
