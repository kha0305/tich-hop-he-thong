#!/bin/sh
set -eu

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE USER order_user WITH PASSWORD '${ORDER_DB_PASSWORD}';
    CREATE USER wms_user WITH PASSWORD '${WMS_DB_PASSWORD}';
    CREATE USER crm_user WITH PASSWORD '${CRM_DB_PASSWORD}';
    CREATE USER tms_user WITH PASSWORD '${TMS_DB_PASSWORD}';

    CREATE DATABASE order_db OWNER order_user;
    CREATE DATABASE wms_db OWNER wms_user;
    CREATE DATABASE crm_db OWNER crm_user;
    CREATE DATABASE tms_db OWNER tms_user;
EOSQL

psql -v ON_ERROR_STOP=1 --username "order_user" --dbname "order_db" <<-EOSQL
    CREATE TABLE IF NOT EXISTS orders (
        order_id VARCHAR(64) PRIMARY KEY,
        customer_id VARCHAR(64) NOT NULL,
        store_id VARCHAR(64) NOT NULL,
        channel VARCHAR(32) NOT NULL DEFAULT 'ECOMMERCE',
        total_amount BIGINT NOT NULL CHECK (total_amount >= 0),
        payment_status VARCHAR(32) NOT NULL,
        status VARCHAR(32) NOT NULL DEFAULT 'ACCEPTED',
        idempotency_key VARCHAR(128) UNIQUE,
        correlation_id VARCHAR(128) NOT NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS order_items (
        id BIGSERIAL PRIMARY KEY,
        order_id VARCHAR(64) NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
        sku VARCHAR(64) NOT NULL,
        quantity INT NOT NULL CHECK (quantity >= 1),
        unit_price BIGINT NOT NULL CHECK (unit_price >= 0)
    );
    CREATE TABLE IF NOT EXISTS batch_sync_logs (
        batch_id VARCHAR(64) PRIMARY KEY,
        store_id VARCHAR(64) NOT NULL,
        record_count INT NOT NULL,
        status VARCHAR(32) NOT NULL,
        correlation_id VARCHAR(128) NOT NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS order_processed_events (
        event_id VARCHAR(128) PRIMARY KEY,
        order_id VARCHAR(64) NOT NULL,
        processed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
EOSQL

psql -v ON_ERROR_STOP=1 --username "wms_user" --dbname "wms_db" <<-EOSQL
    CREATE TABLE IF NOT EXISTS inventory (
        sku VARCHAR(64) PRIMARY KEY,
        product_name VARCHAR(255) NOT NULL,
        unit_price BIGINT NOT NULL CHECK (unit_price >= 0),
        available_quantity INT NOT NULL CHECK (available_quantity >= 0),
        reserved_quantity INT NOT NULL DEFAULT 0 CHECK (reserved_quantity >= 0),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS wms_reservations (
        id BIGSERIAL PRIMARY KEY,
        order_id VARCHAR(64) NOT NULL,
        sku VARCHAR(64) NOT NULL,
        quantity INT NOT NULL CHECK (quantity >= 1),
        status VARCHAR(16) NOT NULL DEFAULT 'RESERVED',
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        UNIQUE (order_id, sku)
    );
    CREATE TABLE IF NOT EXISTS wms_processed_events (
        event_id VARCHAR(128) PRIMARY KEY,
        order_id VARCHAR(64) NOT NULL,
        processed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    INSERT INTO inventory (sku, product_name, unit_price, available_quantity, reserved_quantity)
    VALUES
        ('SKU-ITEM-A', 'Áo thun thể thao ABC', 150000, 100, 0),
        ('SKU-ITEM-B', 'Quần jogger năng động ABC', 280000, 50, 0),
        ('SKU123', 'Giày chạy bộ ABC Pro', 650000, 30, 0)
    ON CONFLICT (sku) DO NOTHING;
EOSQL

psql -v ON_ERROR_STOP=1 --username "crm_user" --dbname "crm_db" <<-EOSQL
    CREATE TABLE IF NOT EXISTS customers (
        customer_id VARCHAR(64) PRIMARY KEY,
        full_name VARCHAR(255) NOT NULL,
        phone VARCHAR(32) NOT NULL,
        points_balance INT NOT NULL DEFAULT 0 CHECK (points_balance >= 0),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS point_transactions (
        id BIGSERIAL PRIMARY KEY,
        customer_id VARCHAR(64) NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
        order_id VARCHAR(64) NOT NULL,
        points_delta INT NOT NULL,
        event_id VARCHAR(128) NOT NULL UNIQUE,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS crm_processed_events (
        event_id VARCHAR(128) PRIMARY KEY,
        order_id VARCHAR(64) NOT NULL,
        processed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    INSERT INTO customers (customer_id, full_name, phone, points_balance)
    VALUES
        ('CUST-8899', 'Nguyễn Văn An', '0901234567', 100),
        ('WALK-IN', 'Khách lẻ tại cửa hàng', '0000000000', 0)
    ON CONFLICT (customer_id) DO NOTHING;
EOSQL

psql -v ON_ERROR_STOP=1 --username "tms_user" --dbname "tms_db" <<-EOSQL
    CREATE TABLE IF NOT EXISTS shipments (
        shipment_id VARCHAR(64) PRIMARY KEY,
        order_id VARCHAR(64) NOT NULL UNIQUE,
        store_id VARCHAR(64) NOT NULL,
        customer_id VARCHAR(64) NOT NULL,
        carrier VARCHAR(64) NOT NULL DEFAULT 'ABC-EXPRESS',
        status VARCHAR(32) NOT NULL DEFAULT 'PENDING_PICKUP',
        event_id VARCHAR(128) NOT NULL UNIQUE,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS tms_processed_events (
        event_id VARCHAR(128) PRIMARY KEY,
        order_id VARCHAR(64) NOT NULL,
        processed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
EOSQL
