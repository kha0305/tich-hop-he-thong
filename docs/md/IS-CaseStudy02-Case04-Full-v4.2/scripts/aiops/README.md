<!-- Nguồn trong zip: scripts/aiops/README.md -->

# AI hỗ trợ kiểm thử và vận hành (Case Study 4.2)

Hai script Python, chỉ dùng thư viện chuẩn (không cần cài thêm gì).

## Yêu cầu chung

- Python 3 đã cài trên máy.
- Ollama đang chạy trên máy (`http://localhost:11434`) và đã pull model:
  `ollama pull llama3.2`
- Chạy từ thư mục gốc của dự án.

## 1. Sinh Postman Collection bằng LLM (`testgen.py`)

Đọc file OpenAPI `docs/api/openapi.json` (mô tả đúng API thật qua gateway),
nhờ LLM sinh ra một Postman Collection (v2.1) gồm request đúng và request lỗi
(không token → 401, body sai → 400, không tìm thấy → 404, hết hàng → 409).

```bash
python scripts/aiops/testgen.py
```

Script chia endpoint thành từng nhóm nhỏ (6 endpoint/nhóm) rồi nhờ LLM sinh
từng nhóm, vì model nhỏ chạy local có cửa sổ nhớ hẹp — gửi cả spec một lần
thì model hay trả về JSON sai. Câu trả lời thô của LLM được lưu kèm ở file
`.debug.txt` cùng thư mục để đối chiếu khi cần.

Kết quả: `tests/postman/IS-CaseStudy02-AI-Generated.postman_collection.json`

- Mở Postman → Import file này, chạy request "00 - Login lay token (JWT)"
  trước rồi mới chạy các request khác.
- Lần chạy LLM đầu có thể mất vài phút vì chạy trên CPU.
- Nếu LLM không trả lời được (Ollama chưa chạy, hết thời gian, JSON sai),
  script tự sinh một collection cơ bản từ spec theo quy tắc và ghi rõ trong
  file là bản theo quy tắc. Chạy lại script khi Ollama sẵn sàng để lấy bản
  do LLM sinh.

## 2. Trợ lý vận hành — đọc log, nhờ LLM phân tích lỗi (`aiops.py`)

Đọc 20 dòng log gần nhất của một container rồi nhờ LLM phân tích nguyên nhân
và gợi ý cách khắc phục.

```bash
python scripts/aiops/aiops.py
python scripts/aiops/aiops.py --container cs02-gateway
python scripts/aiops/aiops.py --container cs02-rabbitmq --lines 30
python scripts/aiops/aiops.py --file error.log
```

- Mặc định đọc container `cs02-tms` (container hay được dừng trong kịch bản 3).
- Nếu LLM không trả lời được, script chẩn đoán theo từ khóa trong log
  (RabbitMQ mất kết nối, 502, hết hàng, token hết hạn...) và ghi rõ nguồn
  là chẩn đoán theo quy tắc.

## Ghi chú cho báo cáo

- 4.1 (AI Data Mapping) dùng ai-service, đã chạy thật bằng Ollama (engine "llm").
- 4.2 dùng 2 script trong thư mục này, cùng model llama3.2 chạy local.
- Mọi kết quả do LLM sinh ra đều được kiểm tra lại bằng code (testgen kiểm tra
  JSON có đúng định dạng Postman không; aiops có chẩn đoán theo quy tắc dự phòng),
  LLM không tự chạy lệnh hay sửa hệ thống.
