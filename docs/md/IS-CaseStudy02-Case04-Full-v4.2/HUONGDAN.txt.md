<!-- Nguồn trong zip: HUONGDAN.txt -->

================================================================================
HUONG DAN CAU HINH, TRIEN KHAI VA KIEM THU HE THONG
Du an: Case Study 02 - Tich hop he thong ban le da kenh (SE445)
================================================================================

0. HUONG DAN CAI DAT POSTMAN
- Buoc 1: Truy cap https://www.postman.com/downloads/ va tai ban Postman for Windows (x64).
- Buoc 2: Chay tep cai dat Postman Setup vua tai ve. Co the dang nhap tai khoan hoac chon "Skip and go to the app" de su dung ngay.
- Buoc 3: Trong giao dien Postman, nhan nut "Import" (goc tren ben trai), chon tep kịch ban kiem thu:
  c:\Users\ASUS\Downloads\IS-CaseStudy02\tests\postman\Case-Study-2-TC01-TC08.postman_collection.json

1. CAU HINH BIEN MOI TRUONG
Mo PowerShell tai thu muc infra va khoi tao tep .env:
  cd c:\Users\ASUS\Downloads\IS-CaseStudy02\infra
  copy .env.example .env

Noi dung tep infra/.env:
  POSTGRES_USER=caseuser
  POSTGRES_PASSWORD=casepass_local
  POSTGRES_DB=retail
  RABBITMQ_USER=caseuser
  RABBITMQ_PASSWORD=casepass_local

Bang phan bo cong mang va dich vu:
- Gateway (Nginx)       : Cong Host 8080  | Cong Container 80   | http://localhost:8080 (Rate limit: 100 req/phut)
- RabbitMQ Management   : Cong Host 15672 | Cong Container 15672| http://localhost:15672 (caseuser / casepass_local)
- RabbitMQ AMQP Broker  : Cong Host 5672  | Cong Container 5672 | Exchange retail.events
- PostgreSQL Database   : Cong Host 5433  | Cong Container 5432 | 4 DB: wms_db, crm_db, tms_db, order_db
- Order Process API     : Noi bo          | Cong Container 3004 | Process API tao don va dieu phoi
- WMS System API        : Noi bo          | Cong Container 3001 | System API quan ly kho va ton kho
- CRM System API        : Noi bo          | Cong Container 3002 | System API quan ly khach va tich diem
- TMS System API        : Noi bo          | Cong Container 3003 | System API quan ly van don giao hang

================================================================================
2. KHOI CHAY HE THONG BANG DOCKER COMPOSE
Khoi chay toan bo 7 container trong nen:
  cd c:\Users\ASUS\Downloads\IS-CaseStudy02\infra
  docker compose up -d --build
  docker compose ps

Trang thai yeu cau:
- cs02-postgres: Up (healthy)
- cs02-rabbitmq: Up (healthy)
- cs02-gateway: Up
- 4 container API (cs02-order, cs02-wms, cs02-crm, cs02-tms): Up

Xem log thoi gian thuc cua order-process (nhan Ctrl+C de thoat):
  docker compose logs -f order-process

================================================================================
3. QUY TRINH KIEM THU CHI TIET TU TC01 DEN TC08 (POSTMAN DESKTOP)

Chuan bi truoc khi kiem thu:
Mo PowerShell tai thu muc goc va chay script reset du lieu ve ban dau (SKU-001 = 20, SKU-002 = 5, CUS-001 = 0):
  cd c:\Users\ASUS\Downloads\IS-CaseStudy02
  .\reset-db.ps1

Trong giao dien Postman, mo Collection "Case Study 02 - TC01-TC08 (Ban Chuan)":

--------------------------------------------------------------------------------
00 - Kiem tra ket noi Gateway (Health Check)
- Chon request: GET 00 - Kiem tra ket noi Gateway (Health Check)
- Nhan Send.
- Mong doi: HTTP 200 OK, Body: {"service":"wms-system","status":"ok"}.

--------------------------------------------------------------------------------
TC01 - Tao don thanh cong (Request hop le, du hang, phat su kien)
1. Chon: POST TC01 - Tao don thanh cong (mua 2 sp SKU-001, gia 150.000)
   - Nhan Send.
   - Mong doi: HTTP 202 Accepted.
   - Body: {"orderId":"ORD-...","status":"PROCESSING","totalAmount":300000,...}.
   - Postman se tu dong luu orderId vao bien collection {{orderId}}.
2. Cho khoang 2-3 giay de RabbitMQ phan phoi su kien cho 3 consumer.
3. Chon: GET TC01 - Tra cuu don (doi 3 giay roi gui)
   - Nhan Send -> Mong doi: HTTP 200 OK, "status": "CONFIRMED".
4. Chon: GET TC01 - Kiem tra ton kho (20 -> 18)
   - Nhan Send -> Mong doi: HTTP 200 OK, "available": 18.
5. Chon: GET TC01 - Kiem tra diem (300)
   - Nhan Send -> Mong doi: HTTP 200 OK, "points": 300 (tich 300.000 / 1.000).
6. Chon: GET TC01 - Kiem tra van don
   - Nhan Send -> Mong doi: HTTP 200 OK, "status": "PENDING_PICKUP".

--------------------------------------------------------------------------------
TC02 - Dat vuot ton kho (Chong ban vuot - Overselling)
1. Chon: POST TC02 - Dat vuot ton kho (dat 100 sp SKU-001, ton kho chi con 18)
   - Nhan Send.
   - Mong doi: HTTP 409 Conflict.
   - Body: {"error":"INSUFFICIENT_STOCK","sku":"SKU-001"}.
2. Chon: GET TC02 - Kiem tra ton kho khong doi (18)
   - Nhan Send -> Mong doi: HTTP 200 OK, "available": 18 (kho giu nguyen).

--------------------------------------------------------------------------------
TC03 - Du lieu khong hop le (Validation)
1. Chon: POST TC03 - Thieu customerId
   - Nhan Send -> Mong doi: HTTP 400 Bad Request, "error": "INVALID_REQUEST".
2. Chon: POST TC03 - Items rong
   - Nhan Send -> Mong doi: HTTP 400 Bad Request, "error": "INVALID_REQUEST".

--------------------------------------------------------------------------------
TC04 - SKU khong ton tai trong kho
1. Chon: POST TC04 - SKU khong ton tai (dat ma SKU-999)
   - Nhan Send.
   - Mong doi: HTTP 404 Not Found, "error": "SKU_NOT_FOUND".

--------------------------------------------------------------------------------
TC05 - Tam dung Consumer CRM (Kiem tra tin nhan dong lai tren Queue)
1. Chon: POST TC05 - Tam dung CRM consumer
   - Nhan Send -> Mong doi: HTTP 200 OK (Consumer CRM ngung lang nghe).
2. Chon: POST TC05 - Tao don khi CRM dung (dat 1 sp SKU-002, gia 80.000)
   - Nhan Send -> Mong doi: HTTP 202 Accepted, luu {{orderId2}}.
   - Kiem tra tren trinh duyet: Truy cap http://localhost:15672/#/queues
     Thay queue "crm.order-created" co cot Ready = 1 (tin nhan dong lai an toan).
3. Chon: GET TC05 - Diem chua cong
   - Nhan Send -> Mong doi: HTTP 200 OK, "points": 300 (chua cong diem).
4. Chon: POST TC05 - Chay lai CRM consumer
   - Nhan Send -> Mong doi: HTTP 200 OK (Consumer CRM kich hoat lai).
   - Kiem tra lai RabbitMQ Management: Cot Ready cua "crm.order-created" ve 0.
5. Chon: GET TC05 - Diem da cong sau khi chay lai
   - Nhan Send -> Mong doi: HTTP 200 OK, "points": 380 (cong bu 80 diem thanh cong).
6. Chon: GET TC05 - Don CONFIRMED sau khi chay lai
   - Nhan Send -> Mong doi: HTTP 200 OK, "status": "CONFIRMED".

--------------------------------------------------------------------------------
TC06 - Phat lai su kien da xu ly (Kiem tra Idempotency - Chong trung lap)
1. Chon: POST TC06 - Phat lai event da xu ly
   - Nhan Send -> Mong doi: HTTP 200 OK, "replayed": true (hoac ok: true).
2. Chon: GET TC06 - Diem khong doi
   - Nhan Send -> Mong doi: HTTP 200 OK, "points": 380 (khong bi cong thanh 460).
3. Chon: GET TC06 - Ton kho khong doi
   - Nhan Send -> Mong doi: HTTP 200 OK, "available": 4 (khong bi tru tiep).

--------------------------------------------------------------------------------
TC07 - Kiem thu thu cong ngat ket noi RabbitMQ (Fault Tolerance & Saga Compensation)
1. Gui don thanh cong: POST TC01 - Tao don thanh cong -> Nhan HTTP 202 Accepted.
2. Dung RabbitMQ trong PowerShell:
     cd c:\Users\ASUS\Downloads\IS-CaseStudy02\infra
     docker compose stop rabbitmq
3. Gui lai don trong Postman: Nhan Send tai POST TC01 - Tao don thanh cong.
   - Mong doi: HTTP 503 Service Unavailable, "error": "BROKER_UNAVAILABLE".
   - Kiem tra log: docker logs cs02-order --tail 10 -> Thong bao don FAILED va nha hang.
   - Kiem tra kho: docker exec cs02-postgres psql -U caseuser -d wms_db -c "SELECT sku, available FROM inventory WHERE sku='SKU-001';"
     Ton kho SKU-001 van giu nguyen 18 (khong bi giu hang ao).
4. Bat lai broker va phuc hoi he thong trong PowerShell:
     cd c:\Users\ASUS\Downloads\IS-CaseStudy02\infra
     docker compose start rabbitmq
     Start-Sleep -Seconds 5
     docker compose restart wms-system crm-system tms-system order-process
     docker restart cs02-gateway
5. Gui lai don tren Postman: Nhan Send tai POST TC01 -> Nhan lai HTTP 202 Accepted binh thuong.

--------------------------------------------------------------------------------
TC08 - Kiem thu tai dong thoi 25 don hang (Concurrency - Chong Race Condition)
1. Chon request: POST TC08 - 25 don dong thoi
2. Nhan Send (cho khoang 6-8 giay de he thong xu ly).
3. Mong doi: HTTP 200 OK.
   Body ket qua:
   - "sent": 25 (da ban du 25 don).
   - "accepted202": 20 (dung 20 don thanh cong vi ton kho luc dau la 20).
   - "rejected409": 5 (dung 5 don bi tu choi do het hang).
   - "finalStock": 0 (ton kho ve dung 0, tuyet doi khong bi am).
   - "ok": true.

--------------------------------------------------------------------------------
Cach 2: Kiem thu tu dong toan bo bang dong lenh (Newman CLI / Node.js)
- Kiem thu Postman collection qua Newman:
    cd c:\Users\ASUS\Downloads\IS-CaseStudy02
    .\reset-db.ps1
    npx newman run tests/postman/Case-Study-2-TC01-TC08.postman_collection.json --env-var "baseUrl=http://127.0.0.1:8080"
  Ket qua tieu chuan: 22/22 Request thanh cong, 46/46 Assertion PASS.

- Kiem thu tu dong qua Node.js:
    cd c:\Users\ASUS\Downloads\IS-CaseStudy02\tests
    npm install
    node test.js
  Ket qua tieu chuan: 30 PASS / 0 FAIL.

================================================================================
4. DUNG VA RESET DU LIEU
- Dung he thong (bao luu du lieu database):
    cd c:\Users\ASUS\Downloads\IS-CaseStudy02\infra
    docker compose down

- Xoa toan bo volume va khoi tao lai tu dau:
    cd c:\Users\ASUS\Downloads\IS-CaseStudy02\infra
    docker compose down -v
    docker compose up -d --build

================================================================================
5. XU LY SU CO NHANH (TROUBLESHOOTING)
- Bi trung cong (Port allocated)   : Tim PID chiem cong bang 'netstat -ano | findstr :8080' roi dung tien trinh.
- Loi mat khau Postgres            : Volume cu luu pass cu -> chay 'docker compose down -v' roi up lai.
- Loi Nginx 502 Bad Gateway        : IP container doi sau restart -> chay 'docker compose exec api-gateway nginx -s reload'.
- Queue khong co tin nhan          : Vao http://localhost:15672 kiem tra binding 'order.created'.
- Tin nhan vao hang doi loi (*.dlq): Loi nghiep vu qua 3 lan thu -> kiem tra log container tuong ung.
================================================================================
