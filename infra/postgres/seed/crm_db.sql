INSERT INTO customers (customer_id, full_name, phone, points_balance)
VALUES
    ('CUST-8899', 'Nguyễn Văn An', '0901234567', 100),
    ('WALK-IN', 'Khách lẻ tại cửa hàng', '0000000000', 0),
    ('CUST-1001', 'Trần Thị Bích Ngọc', '0912345001', 450),
    ('CUST-1002', 'Lê Hoàng Minh', '0912345002', 320),
    ('CUST-1003', 'Phạm Quốc Huy', '0912345003', 780),
    ('CUST-1004', 'Võ Thị Mai Lan', '0912345004', 1250),
    ('CUST-1005', 'Đặng Trung Kiên', '0912345005', 210),
    ('CUST-1006', 'Hoàng Ngọc Thảo', '0912345006', 540),
    ('CUST-1007', 'Bùi Gia Bảo', '0912345007', 90),
    ('CUST-1008', 'Đỗ Minh Tuấn', '0912345008', 660)
ON CONFLICT (customer_id) DO UPDATE SET
    full_name = EXCLUDED.full_name,
    phone = EXCLUDED.phone,
    points_balance = EXCLUDED.points_balance,
    updated_at = NOW();

INSERT INTO point_transactions (customer_id, order_id, points_delta, event_id)
VALUES
    ('CUST-1001', 'ORD-SEED-001', 44, 'evt-seed-001'),
    ('CUST-1002', 'ORD-SEED-002', 49, 'evt-seed-002'),
    ('CUST-1003', 'ORD-SEED-003', 42, 'evt-seed-003'),
    ('CUST-1004', 'ORD-SEED-004', 55, 'evt-seed-004'),
    ('CUST-1005', 'ORD-SEED-005', 36, 'evt-seed-005'),
    ('CUST-1006', 'ORD-SEED-006', 18, 'evt-seed-006'),
    ('CUST-1007', 'ORD-SEED-007', 26, 'evt-seed-007'),
    ('CUST-1008', 'ORD-SEED-008', 35, 'evt-seed-008'),
    ('CUST-1001', 'ORD-SEED-009', 31, 'evt-seed-009'),
    ('CUST-1002', 'ORD-SEED-010', 28, 'evt-seed-010')
ON CONFLICT (event_id) DO NOTHING;

INSERT INTO crm_processed_events (event_id, order_id)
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
