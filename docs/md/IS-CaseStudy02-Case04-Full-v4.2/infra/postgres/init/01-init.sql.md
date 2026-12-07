<!-- Nguồn trong zip: infra/postgres/init/01-init.sql -->

```sql
-- Khoi tao Database per Service (muc logic) theo huong dan Case Study 02.
-- Chay 1 lan duy nhat khi volume Postgres duoc tao. Sua file nay xong phai
-- xoa volume cu (docker compose down -v) roi up lai thi script moi co tac dung.

CREATE DATABASE wms_db;
CREATE DATABASE crm_db;
CREATE DATABASE tms_db;
CREATE DATABASE order_db;

-- ================= WMS: ton kho trung tam =================
\c wms_db
CREATE TABLE inventory (
    sku       TEXT PRIMARY KEY,
    name      TEXT NOT NULL,
    available INT  NOT NULL CHECK (available >= 0),
    price     INT  NOT NULL CHECK (price >= 0)
);
CREATE TABLE reservations (
    id       SERIAL PRIMARY KEY,
    order_id TEXT NOT NULL,
    sku      TEXT NOT NULL REFERENCES inventory(sku),
    quantity INT  NOT NULL CHECK (quantity > 0),
    status   TEXT NOT NULL DEFAULT 'RESERVED' -- RESERVED | CONFIRMED | RELEASED
);
CREATE TABLE processed_events (
    event_id     TEXT PRIMARY KEY,
    processed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
INSERT INTO inventory (sku, name, available, price) VALUES
    ('SKU-001', 'Ao thun nam', 20, 150000),
    ('SKU-002', 'Quan jean',    5,  80000);

-- ================= CRM: khach hang va diem thuong =================
\c crm_db
CREATE TABLE customers (
    id     TEXT PRIMARY KEY,
    name   TEXT NOT NULL,
    points INT  NOT NULL DEFAULT 0 CHECK (points >= 0)
);
CREATE TABLE loyalty_ledger (
    id          SERIAL PRIMARY KEY,
    customer_id TEXT NOT NULL REFERENCES customers(id),
    order_id    TEXT NOT NULL UNIQUE, -- chong cong diem trung 1 don
    points      INT  NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
-- Don da bi thu hoi diem (saga compensation): consumer order.created phai bo qua.
CREATE TABLE reversed_orders (
    order_id    TEXT PRIMARY KEY,
    reversed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE processed_events (
    event_id     TEXT PRIMARY KEY,
    processed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
INSERT INTO customers (id, name, points) VALUES
    ('CUS-001', 'Nguyen Van A', 0);

-- ================= TMS: van don giao hang =================
\c tms_db
CREATE TABLE shipments (
    id          SERIAL PRIMARY KEY,
    order_id    TEXT NOT NULL UNIQUE, -- chong tao 2 van don 1 don hang
    customer_id TEXT NOT NULL,
    address     TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'PENDING_PICKUP' -- PENDING_PICKUP | CANCELLED
);
-- Don da bi huy van don (saga compensation): consumer order.created phai bo qua.
CREATE TABLE cancelled_orders (
    order_id     TEXT PRIMARY KEY,
    cancelled_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE processed_events (
    event_id     TEXT PRIMARY KEY,
    processed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ================= Order Process: don hang =================
\c order_db
CREATE TABLE orders (
    order_id       TEXT PRIMARY KEY,
    customer_id    TEXT NOT NULL,
    items          JSONB NOT NULL,
    total_amount   INT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'PROCESSING', -- PROCESSING | CONFIRMED | FAILED
    correlation_id TEXT NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
```
