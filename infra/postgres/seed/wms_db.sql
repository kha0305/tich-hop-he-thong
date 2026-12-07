INSERT INTO inventory (sku, product_name, unit_price, available_quantity, reserved_quantity)
VALUES
    ('SKU-ITEM-A', 'Áo thun thể thao ABC', 150000, 100, 0),
    ('SKU-ITEM-B', 'Quần jogger năng động ABC', 280000, 50, 0),
    ('SKU123', 'Giày chạy bộ ABC Pro', 650000, 30, 0),
    ('SKU-POLO-01', 'Áo polo nam cổ bẻ ABC', 220000, 80, 1),
    ('SKU-JACKET-02', 'Áo khoác gió chống nước ABC', 490000, 45, 0),
    ('SKU-JEAN-03', 'Quần jean slim fit ABC', 420000, 60, 0),
    ('SKU-BALO-04', 'Balo laptop du lịch ABC', 550000, 35, 0),
    ('SKU-CAP-05', 'Nón lưỡi trai thể thao ABC', 120000, 120, 0),
    ('SKU-SOCK-06', 'Combo 3 đôi vớ cổ cao ABC', 90000, 150, 0),
    ('SKU-BELT-07', 'Thắt lưng da khóa tự động ABC', 260000, 40, 0),
    ('SKU-WALLET-08', 'Ví da nam gập đôi ABC', 350000, 25, 0),
    ('SKU-GLASS-09', 'Kính mát phân cực ABC', 310000, 30, 0),
    ('SKU-TOTE-10', 'Túi tote vải canvas ABC', 140000, 90, 0),
    ('SKU-LOW-01', 'Áo sơ mi linen giới hạn (Tồn thấp)', 380000, 3, 0),
    ('SKU-OUT-01', 'Giày phiên bản giới hạn (Hết hàng)', 1200000, 0, 0)
ON CONFLICT (sku) DO UPDATE SET
    product_name = EXCLUDED.product_name,
    unit_price = EXCLUDED.unit_price,
    available_quantity = EXCLUDED.available_quantity,
    reserved_quantity = EXCLUDED.reserved_quantity,
    updated_at = NOW();

INSERT INTO wms_reservations (order_id, sku, quantity, status)
VALUES
    ('ORD-SEED-001', 'SKU-POLO-01', 2, 'CONFIRMED'),
    ('ORD-SEED-002', 'SKU-JACKET-02', 1, 'CONFIRMED'),
    ('ORD-SEED-003', 'SKU-JEAN-03', 1, 'CONFIRMED'),
    ('ORD-SEED-004', 'SKU-BALO-04', 1, 'CONFIRMED'),
    ('ORD-SEED-005', 'SKU-CAP-05', 3, 'CONFIRMED'),
    ('ORD-SEED-006', 'SKU-SOCK-06', 2, 'CONFIRMED'),
    ('ORD-SEED-007', 'SKU-BELT-07', 1, 'CONFIRMED'),
    ('ORD-SEED-008', 'SKU-WALLET-08', 1, 'CONFIRMED'),
    ('ORD-SEED-009', 'SKU-GLASS-09', 1, 'CONFIRMED'),
    ('ORD-SEED-010', 'SKU-TOTE-10', 2, 'CONFIRMED'),
    ('ORD-SEED-011', 'SKU-POLO-01', 1, 'RESERVED'),
    ('ORD-SEED-012', 'SKU-CAP-05', 1, 'RELEASED')
ON CONFLICT (order_id, sku) DO NOTHING;

INSERT INTO wms_processed_events (event_id, order_id)
VALUES
    ('evt-seed-001', 'ORD-SEED-001'),
    ('evt-seed-002', 'ORD-SEED-002'),
    ('evt-seed-003', 'ORD-SEED-003'),
    ('evt-seed-004', 'ORD-SEED-004'),
    ('evt-seed-005', 'ORD-SEED-005'),
    ('evt-seed-006', 'ORD-SEED-006'),
    ('evt-seed-007', 'ORD-SEED-007'),
    ('evt-seed-008', 'ORD-SEED-008'),
    ('evt-seed-009', 'ORD-SEED-009'),
    ('evt-seed-010', 'ORD-SEED-010')
ON CONFLICT (event_id) DO NOTHING;
