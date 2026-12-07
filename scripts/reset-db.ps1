$ErrorActionPreference = "Stop"
$seedDir = Join-Path (Split-Path -Parent $PSScriptRoot) "infra\postgres\seed"

Write-Host "Đang khôi phục dữ liệu mẫu đầy đủ cho 4 database..."

docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U postgres -d order_db -c "TRUNCATE TABLE order_items, orders, order_processed_events, batch_sync_logs RESTART IDENTITY CASCADE;" | Out-Null
Get-Content (Join-Path $seedDir "order_db.sql") -Raw -Encoding UTF8 | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U postgres -d order_db | Out-Null

docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U postgres -d wms_db -c "TRUNCATE TABLE wms_reservations, wms_processed_events RESTART IDENTITY CASCADE;" | Out-Null
Get-Content (Join-Path $seedDir "wms_db.sql") -Raw -Encoding UTF8 | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U postgres -d wms_db | Out-Null

docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U postgres -d crm_db -c "TRUNCATE TABLE point_transactions, crm_processed_events RESTART IDENTITY CASCADE;" | Out-Null
Get-Content (Join-Path $seedDir "crm_db.sql") -Raw -Encoding UTF8 | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U postgres -d crm_db | Out-Null

docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U postgres -d tms_db -c "TRUNCATE TABLE shipments, tms_processed_events RESTART IDENTITY CASCADE;" | Out-Null
Get-Content (Join-Path $seedDir "tms_db.sql") -Raw -Encoding UTF8 | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U postgres -d tms_db | Out-Null

Write-Host "Đã reset xong: 15 SKUs (SKU-ITEM-A=100, SKU-ITEM-B=50, SKU123=30, SKU-LOW-01=3, SKU-OUT-01=0), 10 khách hàng (CUST-8899=100 điểm), 12 đơn hàng mẫu."
