$ErrorActionPreference = "Stop"

Write-Host "Đang khôi phục dữ liệu mẫu cho 4 database..."

docker compose exec -T postgres psql -U postgres -d order_db -c "TRUNCATE TABLE order_items, orders, order_processed_events, batch_sync_logs RESTART IDENTITY CASCADE;" | Out-Null

docker compose exec -T postgres psql -U postgres -d wms_db -c "
TRUNCATE TABLE wms_reservations, wms_processed_events RESTART IDENTITY CASCADE;
UPDATE inventory SET available_quantity = 100, reserved_quantity = 0, updated_at = NOW() WHERE sku = 'SKU-ITEM-A';
UPDATE inventory SET available_quantity = 50, reserved_quantity = 0, updated_at = NOW() WHERE sku = 'SKU-ITEM-B';
UPDATE inventory SET available_quantity = 30, reserved_quantity = 0, updated_at = NOW() WHERE sku = 'SKU123';
" | Out-Null

docker compose exec -T postgres psql -U postgres -d crm_db -c "
TRUNCATE TABLE point_transactions, crm_processed_events RESTART IDENTITY CASCADE;
UPDATE customers SET points_balance = 100, updated_at = NOW() WHERE customer_id = 'CUST-8899';
UPDATE customers SET points_balance = 0, updated_at = NOW() WHERE customer_id = 'WALK-IN';
" | Out-Null

docker compose exec -T postgres psql -U postgres -d tms_db -c "TRUNCATE TABLE shipments, tms_processed_events RESTART IDENTITY CASCADE;" | Out-Null

Write-Host "Đã reset xong: SKU-ITEM-A=100, SKU-ITEM-B=50, SKU123=30, CUST-8899=100 điểm, orders/shipments trống."
