# Hướng dẫn Cài đặt, Vận hành và Kiểm thử Từng bước — ABC Retail Omnichannel Integration

Tài liệu này hướng dẫn chi tiết từng thao tác từ kiểm tra cấu hình máy, cài đặt phần mềm trên máy mới đến lúc chạy demo, kiểm thử trên CEO Dashboard, Postman, dòng lệnh tự động và xử lý sự cố thường gặp.

---

## Yêu cầu cấu hình máy (Phần cứng, Hệ điều hành & Cổng mạng)

| Thành phần | Mức tối thiểu | Mức khuyến nghị | Ghi chú thực tế đo trên hệ thống |
|---|---|---|---|
| **Hệ điều hành** | Windows 10 64-bit (bản 2004+) hoặc Windows 11 64-bit | Windows 11 64-bit đã bật WSL 2 | Hỗ trợ Docker Desktop WSL 2 backend |
| **CPU & BIOS** | 64-bit, 4 nhân / luồng | 64-bit, 6 nhân trở lên | Bắt buộc bật **Virtualization (Intel VT-x / AMD-V)** trong BIOS/UEFI |
| **RAM** | **8 GB** (trống tối thiểu 4 GB cho Docker + WSL 2) | **16 GB** | `9` container đo thực tế dùng `~1.31 GiB` (riêng `abc-kong-gateway` chiếm `838 MiB`) |
| **Ổ cứng trống** | **10 GB** | **15 GB SSD** | `9` Docker image + volume + build cache đo thực tế chiếm `~2.35 GB` (chưa tính bộ cài Docker Desktop) |
| **Cổng mạng trống** | `3000`, `4000`, `5432`, `5672`, `8000`–`8004`, `15672` | Không chạy Postgres/Kong/Web khác trùng cổng | Có thể đổi cổng Host bên trái trong `docker-compose.yml` nếu bị trùng |
| **Mạng Internet** | Cần lúc tải bộ cài & build lần đầu (`up -d --build`) | Có mạng ổn định để gọi Gemini API | Sau khi build xong, mất mạng vẫn chạy bình thường nhờ chế độ `fallback` |

**Cách kiểm tra nhanh máy đã bật Ảo hóa (Virtualization) chưa:**

- Nhấn `Ctrl + Shift + Esc` mở **Task Manager** -> tab **Performance** -> chọn **CPU** -> nhìn góc dưới bên phải dòng **`Virtualization: Enabled`** là đạt (nếu là `Disabled`, vào BIOS/UEFI bật Intel VT-x / SVM Mode rồi lưu lại).

---

## Bước 0. Chuẩn bị & Cài đặt cho máy mới tinh (chưa cài gì hết)

### 0.1. Bật WSL 2 (nền tảng bắt buộc cho Docker trên Windows 10/11)
1. Mở **PowerShell với quyền Administrator** (Chuột phải nút Start -> **Terminal (Admin)** hoặc **Windows PowerShell (Admin)**).
2. Chạy lệnh sau nếu máy chưa từng bật WSL 2:

```powershell
wsl --install
```

3. Nếu Windows báo cần **Restart** máy để hoàn tất cài WSL 2 thì khởi động lại máy trước khi cài Docker Desktop.

### 0.2. Cài nhanh phần mềm bằng `winget` (khuyên dùng, đỡ bấm tay)
Mở **PowerShell** (có sẵn trên mọi Windows 10/11) và chạy các lệnh tương ứng:

- **Bắt buộc để chạy hệ thống (Docker + Git):**

```powershell
winget install -e --id Docker.DockerDesktop
winget install -e --id Git.Git
```

- **Tùy chọn (chỉ cài nếu cần chạy test Python / AIOps hoặc bấm API thủ công bằng Postman):**

```powershell
winget install -e --id Python.Python.3.11
winget install -e --id Postman.Postman
```

- *(Nếu máy không dùng được `winget` thì tải file cài trực tiếp tại: Docker Desktop `https://www.docker.com/products/docker-desktop/`, Git `https://git-scm.com/download/win`, Python 3.11 `https://www.python.org/downloads/`, Postman `https://www.postman.com/downloads/`. Khi cài Python bằng file `.exe`, bắt buộc tick vào ô **`Add python.exe to PATH`**.)*
- **Lưu ý sau khi cài xong:** Đóng cửa sổ PowerShell cũ và mở cửa sổ PowerShell mới để Windows nhận các lệnh `docker`, `git`, `python`.

### 0.3. Cấu hình Docker Desktop chuẩn trước khi chạy lần đầu
1. Mở **Docker Desktop**. Ở màn hình chào lần đầu, có thể bấm **`Continue without signing in`** (không bắt buộc đăng nhập tài khoản Docker).
2. Bấm biểu tượng bánh răng **Settings** (góc trên bên phải) và kiểm tra 3 mục sau:
    - **Settings -> General:** Đảm bảo đang tích **`Use the WSL 2 based engine`** (bắt buộc để container ổn định và CEO Dashboard đọc được `/var/run/docker.sock`). Tùy chọn tích thêm **`Start Docker Desktop when you sign in to your computer`** nếu muốn tự khởi động cùng Windows.
    - **Settings -> Resources -> Advanced (hoặc Task Manager):** Đảm bảo máy còn trống tối thiểu **4 GB RAM** để `9` container chạy mượt.
    - **Settings -> Docker Engine:** Giữ nguyên mặc định; nếu bạn có chỉnh gì xong nhớ bấm **Apply & restart**.
3. Chờ góc dưới bên trái Docker Desktop hiện nhãn xanh **`Engine running`** là sẵn sàng.

### 0.4. Cài thư viện Python (chỉ cần nếu bạn chạy `tests/` hoặc `scripts/aiops/`)
Nếu chỉ chạy hệ thống qua Docker và mở web Dashboard (`http://localhost:3000`) thì **không cần** bước này. Nếu muốn chạy test Python trên máy Windows:

```powershell
python -m pip install --upgrade pip
pip install fastapi uvicorn httpx pydantic pyyaml python-docx
```

---

## Bước 1. Lấy mã nguồn và Tạo tệp `.env` tự động (1 cú click)

*(Nếu bạn đang dùng chính máy đã cài sẵn file `.env` và đã có nhóm `tich-hop-he-thong` trong Docker Desktop, có thể bỏ qua Bước 1 và xem thẳng Bước 2.2.)*

1. Mở PowerShell tại nơi muốn lưu dự án và tải mã nguồn (hoặc giải nén thư mục dự án):

```powershell
git clone https://github.com/kha0305/tich-hop-he-thong.git
cd tich-hop-he-thong
```

2. Tạo tệp `.env` chứa mật khẩu và khóa bảo mật ngẫu nhiên bằng **1 trong 2 cách**:
    - **Cách A (Khuyên dùng — bấm đúp chuột):** Mở thư mục `scripts/` -> bấm đúp vào tệp **`init-env.bat`**.
    - **Cách B (Gõ lệnh trong PowerShell):**

```powershell
.\scripts\init-env.bat
```

3. Khi cửa sổ hỏi `Nhập GEMINI_API_KEY`:
    - Nếu đã có API Key của Google Gemini: dán vào rồi nhấn **Enter** (hệ thống sẽ gọi model `gemini-3-flash-preview`).
    - Nếu chưa có key: nhấn **Enter** để bỏ qua — hệ thống vẫn chạy bình thường bằng chế độ `fallback` nội bộ.
4. **Quy tắc an toàn:** Tệp `.env` được tạo ở thư mục gốc và đã nằm trong `.gitignore`, tuyệt đối không đẩy tệp `.env` lên GitHub. Script mặc định **không ghi đè** nếu `.env` đã tồn tại (muốn tạo lại từ đầu mới truyền thêm `-Force`).

---

## Bước 2. Khởi chạy toàn bộ 9 Containers

### 2.1. Chạy lần đầu tiên trên máy mới (hoặc sau khi sửa code / `.env`)
1. Đảm bảo **Docker Desktop** đang mở (`Engine running`).
2. Mở PowerShell tại thư mục gốc dự án (`D:\Do-an\Tich Hop He Thong` hoặc thư mục bạn vừa clone) và chạy:

```powershell
docker compose up -d --build
```

3. Lần đầu tiên Docker sẽ tải Image nền và build 6 service Python (mất khoảng **2–4 phút**, cần Internet).
4. Kiểm tra trạng thái cả `9` container:

```powershell
docker compose ps
```

5. Yêu cầu đạt chuẩn: tất cả **`9/9` container** đều hiện trạng thái **`Up ... (healthy)`**:
    - `abc-postgres` (`5432`)
    - `abc-rabbitmq` (`5672`, giao diện `15672`)
    - `abc-mock-wms` (`8001`)
    - `abc-mock-crm` (`8002`)
    - `abc-mock-tms` (`8003`)
    - `abc-ai-service` (`8004`)
    - `abc-integration-service` (`4000`)
    - `abc-kong-gateway` (`8000`)
    - `abc-dashboard-service` (`3000`)

### 2.2. Bật / Tắt nhanh bằng chuột ở các lần sau (không cần gõ lệnh)
- Mở **Docker Desktop** -> mục **Containers**.
- Bạn sẽ thấy nhóm **`tich-hop-he-thong`**:
    - Bấm dấu mũi tên **`>`** bên trái để mở rộng xem đủ `9` container, bấm thẳng vào link cổng (như `3000:3000`) hoặc xem Log từng cái.
    - Muốn tạm dừng cuối ngày: bấm nút **ô vuông xanh (Stop)** — dữ liệu database vẫn được giữ nguyên.
    - Lần sau dùng tiếp: bấm nút **tam giác (Start)** — cả `9` container tự chạy lại theo đúng thứ tự.
    - **Chú ý:** Chỉ cần chạy lại lệnh `docker compose up -d --build` nếu bạn mới sửa code trong `src/` hoặc mới đổi giá trị trong `.env`. Không bấm biểu tượng thùng rác đỏ nếu không muốn xóa stack.

---

## Bước 3. Dữ liệu mẫu phong phú có sẵn trong hệ thống

Ngay khi `abc-postgres` khởi tạo lần đầu trên máy mới (hoặc sau khi chạy `.\scripts\reset-db.ps1`), hệ thống tự động nạp bộ dữ liệu đầy đủ từ thư mục `infra/postgres/seed/`:

| Hệ thống / Database | Số lượng có sẵn | Các mã chính & mục đích test |
|---|---|---|
| WMS (`wms_db.inventory`) | **`15` SKU** | `SKU-ITEM-A` (`100` cái, `150.000đ`), `SKU-ITEM-B` (`50` cái, `280.000đ`), `SKU123` (`30` cái, `650.000đ`), 10 mặt hàng bán lẻ (`SKU-POLO-01` .. `SKU-TOTE-10`), `SKU-LOW-01` (tồn **`3`**, test đặt vượt tồn kho), `SKU-OUT-01` (tồn **`0`**, test hết hàng `409`) |
| CRM (`crm_db.customers`) | **`10` khách hàng** | `CUST-8899` (Nguyễn Văn An, `100` điểm), `WALK-IN` (`0` điểm), cùng `CUST-1001` .. `CUST-1008` (điểm từ `90` đến `1.250`) |
| Order / TMS (`order_db`, `tms_db`) | **`12` đơn hàng mẫu** | `ORD-SEED-001` .. `ORD-SEED-010` (`CONFIRMED` kèm vận đơn & giao dịch điểm), `ORD-SEED-011` (`ACCEPTED`, đang giữ hàng `RESERVED`), `ORD-SEED-012` (`FAILED`, đã nhả hàng `RELEASED` & hủy vận đơn `CANCELLED`) |

Nhờ `12` đơn hàng mẫu trải trong 10 phút gần nhất, khi vừa mở **CEO Dashboard (`http://localhost:3000`)**, biểu đồ lưu lượng đơn/phút và các ô KPI sẽ có sẵn số liệu ngay lập tức.

Để khôi phục toàn bộ dữ liệu về đúng bảng trên trong 1 giây bất kỳ lúc nào, mở PowerShell tại thư mục gốc chạy:

```powershell
.\scripts\reset-db.ps1
```

---

## Bước 4. Chạy và Demo từng kịch bản trên CEO Dashboard (`http://localhost:3000`)

1. Mở trình duyệt bất kỳ truy cập: **`http://localhost:3000`**.
2. Kiểm tra góc trên bên phải hiện nhãn màu xanh **`SSE LIVE (3s)`**.
3. Thực hiện lần lượt 5 kịch bản ngay trên màn hình:

### Kịch bản 1 — Đặt hàng chuẩn (Sync giữ kho + Async RabbitMQ)
1. Nhìn số liệu ban đầu: `SKU-ITEM-A: 100`, `Điểm CRM: 100`, `Tổng đơn hàng: 12` (`CONFIRMED: 10 | ACCEPTED: 1 | FAILED: 1`).
2. Bấm nút **`Scenario 1: Tạo đơn hàng chuẩn`**.
3. Kết quả quan sát:
    - Khung **Nhật ký kết quả kịch bản gần nhất** trả về mã trạng thái `202` và `"live_status": "CONFIRMED"`.
    - Sau tối đa 3 giây (SSE tự cập nhật, không cần F5): **Tổng đơn hàng** tăng từ `12` lên `13`, `SKU-ITEM-A` giảm còn `99`, điểm `CUST-8899` tăng lên `115` (`150.000 // 10.000 = +15` điểm).

### Kịch bản 2 — Tra cứu tồn kho & Rate Limiting Kong (`429`)
1. Bấm nút **`Scenario 2: Spam 50 Request (429)`**.
2. Kết quả quan sát:
    - Biểu đồ **Kết quả kiểm thử Rate Limiting Kong** hiển thị cột xanh **`200 OK`** và cột đỏ **`429 Rate Limited`** (Kong chặn các request vượt ngưỡng `15 req/s`).
    - **Mẹo:** Sau khi bấm Spam, chờ khoảng **2–5 giây** cho cửa sổ Rate Limit giây mở lại rồi mới bấm kịch bản khác.

### Kịch bản 3A — Dừng / Bật lại container Mock TMS (Queue Buffering)
1. Bấm nút **`Scenario 3A: Dừng Mock TMS`**. Chờ 3 giây thấy `mock-tms` chuyển **`OFFLINE`** và container `abc-mock-tms` chuyển **`STOPPED`**.
2. Bấm **`Scenario 1: Tạo đơn hàng chuẩn`** -> đơn vẫn tiếp nhận `202` bình thường, nhưng ở bảng **Hàng đợi RabbitMQ & DLQ**, hàng đợi `q.tms.shipment-create` có cột `Ready = 1` (tin nhắn nằm chờ an toàn, không mất đơn).
3. Bấm **`Scenario 3A: Bật lại Mock TMS`** -> sau vài giây `mock-tms` lên **`ONLINE`** trở lại, cột `Ready` của `q.tms.shipment-create` tự rút về `0` và đơn hàng hoàn tất `CONFIRMED`.

### Kịch bản 3B — Lỗi xử lý Retry 3 lần -> Dead Letter Queue (`q.dlq.orders`)
1. Đảm bảo `mock-tms` đang `ONLINE`.
2. Bấm nút màu vàng **`Scenario 3B: Kích hoạt lỗi TMS (Retry 3 lần -> Đẩy vào DLQ)`**.
3. Kết quả quan sát:
    - Consumer `mock-tms` thử xử lý lại `3` lần (`x-retry: 1 -> 2 -> 3`) rồi đẩy tin nhắn sang `q.dlq.orders`.
    - Ô KPI **Dead Letter Queue** chuyển sang nền đỏ cảnh báo **`CANH BAO DLQ — Có tin nhắn lỗi cần kiểm tra`**, dòng `q.dlq.orders` trong bảng hàng đợi hiện màu đỏ.
4. Bấm nút **`Xem DLQ`** trên ô Dead Letter Queue -> hộp thoại hiện nội dung chi tiết payload đơn hàng bị lỗi (tin nhắn vẫn được giữ nguyên trên queue để vận hành kiểm tra).

### Kịch bản 4 — AI Data Mapping POS cũ sang Canonical JSON
1. Ở khung **AI Data Mapping POS cũ (Scenario 4)**:
    - Bấm nút **`Mẫu JSON`** (hoặc **`Mẫu XML`**), bạn cũng có thể tự gõ JSON/XML bất kỳ theo các trường như `MA_SP`, `SOLUONG`, `GIABAN`.
    - Bấm nút **`Chuyển đổi sang Canonical JSON`**.
2. Kết quả quan sát:
    - Trả về `canonical_payload: { "sku": "SKU123", "quantity": 5, "unitPrice": 150000 }`.
    - Trường `mapping_source` ghi **`gemini`** (nếu có `GEMINI_API_KEY` hợp lệ) hoặc **`fallback`** (nếu chạy bằng bảng ánh xạ nội bộ).
    - Thử xóa trường `SOLUONG` rồi bấm lại -> hệ thống chặn và trả lỗi `422 AI_MAPPING_UNPARSEABLE` (bảo vệ schema).

### Kịch bản 5 — Giám sát sức khỏe toàn bộ hệ thống
- Quan sát khung **Sức khỏe Hệ thống & Container**: cả `6` dịch vụ (`kong-gateway`, `integration-service`, `mock-wms`, `mock-crm`, `mock-tms`, `ai-service`) báo `ONLINE` kèm độ trễ `ms`, và đủ `9` container báo `UP`.

---

## Bước 5. Kiểm thử từng API bằng Postman Desktop

### 5.1. Import và cấu hình Environment (chỉ làm 1 lần)
1. Mở Postman -> bấm **Import** (góc trên bên trái) -> chọn 2 file:
    - `postman/integration-project.postman_collection.json`
    - `postman/local.postman_environment.json`
2. Ở góc trên bên phải Postman, đổi **No Environment** sang **`ABC Retail - Local`**.
3. Mở PowerShell tại thư mục dự án chạy lệnh sau để xem 2 khóa bí mật cục bộ của bạn:

```powershell
Select-String -Path .env -Pattern "AUTH_CLIENT_SECRET|INTERNAL_API_KEY"
```

4. Trong Postman, mở mục **Environments** (cột trái) -> chọn **`ABC Retail - Local`** -> dán 2 giá trị vừa xem vào cột **Current value**:
    - `client_secret` = giá trị `AUTH_CLIENT_SECRET`
    - `internal_api_key` = giá trị `INTERNAL_API_KEY`
5. Bấm **`Ctrl + S`** để lưu.

### 5.2. Thứ tự chạy các request trong `ABC Retail - Omnichannel Integration API`
1. **`01. Health Check` -> `Kiểm tra trạng thái Gateway / Integration Service`** -> bấm **Send** -> ra `200 OK`.
2. **`02. Auth - Lấy JWT Token` -> `Cấp JWT Token cho kênh bán hàng`** -> bấm **Send** -> ra `200 OK` (script tự lưu `access_token` vào Environment để mọi request phía sau tự dùng).
3. **`03. Scenario 2 - Tra cứu tồn kho (Sync)` -> `Tra cứu tồn kho thời gian thực (< 200ms)`** -> bấm **Send** -> ra `200 OK`.
4. **`04. Scenario 1 - Đặt hàng (Async + RabbitMQ)`:**
    - Bấm **`Tạo đơn hàng mới (202 Accepted < 50ms)`** -> bấm **Send** -> ra `202 Accepted`. *(Nếu chạy lại lần 2 mà `ORD-2026-001` đã `CONFIRMED`, hãy chạy `.\scripts\reset-db.ps1` hoặc sửa biến `test_order_id` trước khi gửi).*
    - Đợi ~1 giây rồi bấm **`Tra cứu trạng thái đơn hàng vừa tạo`** -> bấm **Send** -> thấy `status` chuyển thành **`CONFIRMED`**.
    - Bấm **`Thống kê đơn hàng (Dashboard Stats)`** -> xem số liệu tổng hợp.
5. **`05. Batch Sync & AI Mapping (Scenario 4)`:**
    - Chạy **`AI Mapping - Xem bảng ánh xạ chuẩn`** (`200 OK`).
    - Chạy **`AI Mapping dữ liệu POS cũ sang Canonical JSON`** (`200 OK`).
    - *(Bỏ qua request `Đồng bộ danh mục theo lô (Batch <= 100)` vì chỉ là bản khai báo mẫu OpenAPI, chưa cài route xử lý.)*
6. **`06. System APIs nội bộ (Mock WMS / CRM / TMS)`:**
    - Chạy lần lượt các request tra cứu/giữ/nhả hàng WMS, tra cứu khách hàng/điểm CRM và tra cứu vận đơn TMS (tất cả dùng `X-API-Key`).

---

## Bước 6. Kiểm thử tự động, RabbitMQ UI và Công cụ AIOps

### 6.1. Chạy toàn bộ bộ kiểm thử tự động (`18` tests)
Mở PowerShell tại thư mục gốc:

```powershell
.\scripts\reset-db.ps1
$env:RUN_E2E="1"; python -m unittest discover -s tests -v
.\scripts\reset-db.ps1
```

- Nếu Docker đang tắt và chỉ muốn chạy `13` unit tests nội bộ:

```powershell
Remove-Item Env:RUN_E2E -ErrorAction SilentlyContinue
python -m unittest discover -s tests -v
```

### 6.2. Xem giao diện quản trị RabbitMQ
- Truy cập **`http://localhost:15672`**.
- Đăng nhập bằng `RABBITMQ_DEFAULT_USER` và `RABBITMQ_DEFAULT_PASS` trong `.env`.
- Vào tab **Queues and Streams** để quan sát trực tiếp các queue `q.wms.inventory-update`, `q.crm.points-add`, `q.tms.shipment-create`, `q.crm.order-failed`, `q.tms.order-failed` và `q.dlq.orders`.

### 6.3. Chạy 2 script AIOps
- Sinh Postman Collection tự động từ `docs/api/openapi.yaml` (lưu ra `postman/ai-generated.postman_collection.json`):

```powershell
python scripts/aiops/testgen.py
```

- Đọc 30 dòng log cuối của container `abc-mock-tms` để phân tích nguyên nhân lỗi và gợi ý cách sửa:

```powershell
python scripts/aiops/aiops.py --container abc-mock-tms --lines 30
```

---

## Bước 7. Tắt hệ thống & Xử lý sự cố nhanh

### 7.1. Lệnh tắt hệ thống
- Tắt container, giữ nguyên dữ liệu DB: `docker compose down`
- Tắt container và **xóa sạch volume DB** (để khởi tạo lại từ `init-dbs.sh`): `docker compose down -v`

### 7.2. Bảng xử lý các lỗi thường gặp

| Hiện tượng | Nguyên nhân | Cách khắc phục nhanh |
|---|---|---|
| `docker info` báo không kết nối được `dockerDesktopLinuxEngine` | Docker Desktop chưa bật hoặc chưa khởi động xong | Mở Docker Desktop trên Windows, đợi hiện `Engine running` |
| Báo lỗi trùng cổng (`port is already allocated`) | Máy đã có sẵn Postgres (`5432`), Web (`3000`/`8000`) đang chạy | Tắt ứng dụng chiếm cổng trên Windows hoặc đổi cổng host trong `docker-compose.yml` |
| Đã thêm/sửa `GEMINI_API_KEY` trong `.env` nhưng web vẫn chạy `fallback` | Container `abc-ai-service` vẫn giữ biến môi trường cũ lúc chưa sửa `.env` | Chạy lại `docker compose up -d ai-service` |
| Sửa `infra/kong/kong.yml.template` nhưng Kong chưa nhận route mới | Kong chỉ render `/tmp/kong.yml` lúc container khởi động | Chạy `docker compose up -d --force-recreate kong-gateway` |
| Postman báo `401 Unauthorized` | Thiếu `access_token`, token hết hạn sau 1 giờ hoặc sai `client_secret` | Kiểm tra lại `client_secret` khớp `.env` rồi chạy lại request `02. Auth - Lấy JWT Token` |
| Postman báo `403 INTERNAL_AUTH_FAILED` ở thư mục `06.` | `internal_api_key` trong Postman Environment chưa khớp `INTERNAL_API_KEY` trong `.env` | Dán lại đúng giá trị từ `.env` và nhấn `Ctrl + S` |
| Đặt đơn bị `409 INSUFFICIENT_STOCK` sau khi test nhiều lần | Tồn kho mẫu đã bị mua hết về `0` | Chạy `.\scripts\reset-db.ps1` để khôi phục tồn kho ban đầu |
| Lỗi `docker-credential-desktop` khi build trên máy mới | Docker CLI trỏ tới credential store không có sẵn trong PATH | Mở `%USERPROFILE%\.docker\config.json`, xóa dòng `"credsStore": "desktop"` rồi build lại |
