INSERT INTO shipments (shipment_id, order_id, store_id, customer_id, carrier, status, event_id)
VALUES
    ('SHP-SEED-001', 'ORD-SEED-001', 'STORE-001', 'CUST-1001', 'ABC-EXPRESS', 'DELIVERED', 'evt-seed-001'),
    ('SHP-SEED-002', 'ORD-SEED-002', 'STORE-002', 'CUST-1002', 'ABC-EXPRESS', 'DELIVERED', 'evt-seed-002'),
    ('SHP-SEED-003', 'ORD-SEED-003', 'STORE-015', 'CUST-1003', 'ABC-EXPRESS', 'IN_TRANSIT', 'evt-seed-003'),
    ('SHP-SEED-004', 'ORD-SEED-004', 'STORE-003', 'CUST-1004', 'ABC-EXPRESS', 'IN_TRANSIT', 'evt-seed-004'),
    ('SHP-SEED-005', 'ORD-SEED-005', 'STORE-015', 'CUST-1005', 'ABC-EXPRESS', 'PENDING_PICKUP', 'evt-seed-005'),
    ('SHP-SEED-006', 'ORD-SEED-006', 'STORE-004', 'CUST-1006', 'ABC-EXPRESS', 'PENDING_PICKUP', 'evt-seed-006'),
    ('SHP-SEED-007', 'ORD-SEED-007', 'STORE-005', 'CUST-1007', 'ABC-EXPRESS', 'PENDING_PICKUP', 'evt-seed-007'),
    ('SHP-SEED-008', 'ORD-SEED-008', 'STORE-001', 'CUST-1008', 'ABC-EXPRESS', 'PENDING_PICKUP', 'evt-seed-008'),
    ('SHP-SEED-009', 'ORD-SEED-009', 'STORE-002', 'CUST-1001', 'ABC-EXPRESS', 'PENDING_PICKUP', 'evt-seed-009'),
    ('SHP-SEED-010', 'ORD-SEED-010', 'STORE-015', 'CUST-1002', 'ABC-EXPRESS', 'PENDING_PICKUP', 'evt-seed-010'),
    ('SHP-SEED-012', 'ORD-SEED-012', 'STORE-004', 'CUST-1004', 'ABC-EXPRESS', 'CANCELLED', 'evt-seed-012')
ON CONFLICT (order_id) DO NOTHING;

INSERT INTO tms_processed_events (event_id, order_id)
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
    ('evt-seed-010', 'ORD-SEED-010'),
    ('evt-seed-012', 'ORD-SEED-012')
ON CONFLICT (event_id) DO NOTHING;
