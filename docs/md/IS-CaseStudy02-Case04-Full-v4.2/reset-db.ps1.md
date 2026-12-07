<!-- Nguồn trong zip: reset-db.ps1 -->

```powershell
# Script reset du lieu co so du lieu Case Study 02 ve trang thai ban dau
Write-Host "Dang reset du lieu he thong..." -ForegroundColor Cyan

# 1. Reset WMS Database (Kho hang: SKU-001 = 20, SKU-002 = 5)
docker exec cs02-postgres psql -U caseuser -d wms_db -c "TRUNCATE inventory, reservations, processed_events RESTART IDENTITY CASCADE; INSERT INTO inventory(sku,name,available,price) VALUES ('SKU-001','Ao thun nam',20,150000),('SKU-002','Quan jean',5,80000);"

# 2. Reset CRM Database (Khach hang: CUS-001 = 0 diem)
docker exec cs02-postgres psql -U caseuser -d crm_db -c "TRUNCATE customers, loyalty_ledger, reversed_orders, processed_events RESTART IDENTITY CASCADE; INSERT INTO customers(id,name,points) VALUES ('CUS-001','Nguyen Van A',0);"

# 3. Reset TMS Database (Van don: Xoa toan bo van don cu)
docker exec cs02-postgres psql -U caseuser -d tms_db -c "TRUNCATE shipments, cancelled_orders, processed_events RESTART IDENTITY CASCADE;"

# 4. Reset Order Database (Don hang: Xoa toan bo don hang cu)
docker exec cs02-postgres psql -U caseuser -d order_db -c "TRUNCATE orders, processed_events RESTART IDENTITY CASCADE;"

Write-Host "Da reset thanh cong! Ton kho: SKU-001 = 20, SKU-002 = 5. Diem: CUS-001 = 0." -ForegroundColor Green
```
