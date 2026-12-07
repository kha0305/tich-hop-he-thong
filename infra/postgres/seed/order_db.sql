INSERT INTO orders (order_id, customer_id, store_id, channel, total_amount, payment_status, status, idempotency_key, correlation_id, created_at)
VALUES
    ('ORD-SEED-001', 'CUST-1001', 'STORE-001', 'ECOMMERCE', 440000, 'PAID', 'CONFIRMED', 'idem-seed-001', 'corr-seed-001', NOW() - INTERVAL '9 minutes'),
    ('ORD-SEED-002', 'CUST-1002', 'STORE-002', 'ECOMMERCE', 490000, 'PAID', 'CONFIRMED', 'idem-seed-002', 'corr-seed-002', NOW() - INTERVAL '9 minutes'),
    ('ORD-SEED-003', 'CUST-1003', 'STORE-015', 'POS', 420000, 'PAID', 'CONFIRMED', 'idem-seed-003', 'corr-seed-003', NOW() - INTERVAL '8 minutes'),
    ('ORD-SEED-004', 'CUST-1004', 'STORE-003', 'MOBILE', 550000, 'PAID', 'CONFIRMED', 'idem-seed-004', 'corr-seed-004', NOW() - INTERVAL '7 minutes'),
    ('ORD-SEED-005', 'CUST-1005', 'STORE-015', 'POS', 360000, 'PAID', 'CONFIRMED', 'idem-seed-005', 'corr-seed-005', NOW() - INTERVAL '6 minutes'),
    ('ORD-SEED-006', 'CUST-1006', 'STORE-004', 'ECOMMERCE', 180000, 'PAID', 'CONFIRMED', 'idem-seed-006', 'corr-seed-006', NOW() - INTERVAL '6 minutes'),
    ('ORD-SEED-007', 'CUST-1007', 'STORE-005', 'MOBILE', 260000, 'PAID', 'CONFIRMED', 'idem-seed-007', 'corr-seed-007', NOW() - INTERVAL '5 minutes'),
    ('ORD-SEED-008', 'CUST-1008', 'STORE-001', 'ECOMMERCE', 350000, 'PAID', 'CONFIRMED', 'idem-seed-008', 'corr-seed-008', NOW() - INTERVAL '4 minutes'),
    ('ORD-SEED-009', 'CUST-1001', 'STORE-002', 'MOBILE', 310000, 'PAID', 'CONFIRMED', 'idem-seed-009', 'corr-seed-009', NOW() - INTERVAL '3 minutes'),
    ('ORD-SEED-010', 'CUST-1002', 'STORE-015', 'POS', 280000, 'PAID', 'CONFIRMED', 'idem-seed-010', 'corr-seed-010', NOW() - INTERVAL '2 minutes'),
    ('ORD-SEED-011', 'CUST-1003', 'STORE-003', 'ECOMMERCE', 220000, 'PENDING', 'ACCEPTED', 'idem-seed-011', 'corr-seed-011', NOW() - INTERVAL '1 minute'),
    ('ORD-SEED-012', 'CUST-1004', 'STORE-004', 'MOBILE', 120000, 'PAID', 'FAILED', 'idem-seed-012', 'corr-seed-012', NOW() - INTERVAL '1 minute')
ON CONFLICT (order_id) DO NOTHING;

INSERT INTO order_items (order_id, sku, quantity, unit_price)
SELECT v.order_id, v.sku, v.quantity, v.unit_price
FROM (VALUES
    ('ORD-SEED-001', 'SKU-POLO-01', 2, 220000),
    ('ORD-SEED-002', 'SKU-JACKET-02', 1, 490000),
    ('ORD-SEED-003', 'SKU-JEAN-03', 1, 420000),
    ('ORD-SEED-004', 'SKU-BALO-04', 1, 550000),
    ('ORD-SEED-005', 'SKU-CAP-05', 3, 120000),
    ('ORD-SEED-006', 'SKU-SOCK-06', 2, 90000),
    ('ORD-SEED-007', 'SKU-BELT-07', 1, 260000),
    ('ORD-SEED-008', 'SKU-WALLET-08', 1, 350000),
    ('ORD-SEED-009', 'SKU-GLASS-09', 1, 310000),
    ('ORD-SEED-010', 'SKU-TOTE-10', 2, 140000),
    ('ORD-SEED-011', 'SKU-POLO-01', 1, 220000),
    ('ORD-SEED-012', 'SKU-CAP-05', 1, 120000)
) AS v(order_id, sku, quantity, unit_price)
WHERE NOT EXISTS (SELECT 1 FROM order_items oi WHERE oi.order_id = v.order_id);
