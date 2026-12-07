<!-- Nguồn trong zip: services/crm-system/README.md -->

# CRM System API (cổng 3002)
Quản lý khách hàng và điểm thưởng.
## Chạy
Docker: tự chạy trong `docker compose up -d --build` (thư mục infra).
Host: `npm install` rồi `npm start` (copy `.env.example` thành `.env` trước).
## Biến môi trường
`PORT`, `PGHOST`, `PGUSER`, `PGPASSWORD`, `PGDATABASE` (crm_db), `RABBITMQ_URL`, `ALLOW_TEST_ENDPOINTS` (true/false).
## Endpoint
- `GET /health`
- `GET /customers/:id` → 200 | 404
- `POST /loyalty/points` `{customerId,orderId,points}` → chống cộng trùng bằng `UNIQUE(order_id)`
- `GET /loyalty/orders/:orderId`
- Endpoint kiểm thử (chỉ khi `ALLOW_TEST_ENDPOINTS=true`): `POST /test/pause-consumer`, `POST /test/resume-consumer`, `POST /test/replay-last-event`
## Kiểm thử
Consumer `crm.order-created`: cộng điểm (quy ước 1000đ = 1 điểm), idempotent; consumer `crm.order-failed`: thu hồi điểm (saga), chống race 2 chiều bằng `reversed_orders`.
