<!-- Nguồn trong zip: docs/requirements/02-api-contract.md -->

# API Contract — Case Study 02
Base URL qua Gateway: `http://localhost:8080`. Gateway cắt tiền tố `/api/<ten>/`
trước khi chuyển tiếp (ví dụ `/api/wms/health` → `/health` ở WMS).

## Quy ước mã lỗi
| HTTP | Mã | Ý nghĩa |
|---|---|---|
| 200/201 | — | Thành công |
| 202 | — | Đã tiếp nhận đơn, đang xử lý nền |
| 400 | INVALID_REQUEST | Thiếu/sai dữ liệu đầu vào |
| 404 | SKU_NOT_FOUND / CUSTOMER_NOT_FOUND / ORDER_NOT_FOUND | Không tồn tại |
| 409 | INSUFFICIENT_STOCK | Không đủ tồn kho |
| 429 | — | Vượt rate limit (100 req/phút/IP) |
| 503 | BROKER_UNAVAILABLE | Không publish được sự kiện (không báo thành công giả) |

## Order Process API
- `GET /health` → `{service, status}`
- `POST /orders` — Body: `{customerId, items:[{sku, quantity}], shippingAddress?}`
  → 202 `{orderId, status:"PROCESSING", totalAmount, correlationId}` | 400 | 404 | 409 | 503
- `GET /orders/:id` → đơn + `status` suy ra (`PROCESSING`/`CONFIRMED`/`FAILED`)
  kèm `wms` (giữ hàng), `crm` (điểm), `tms` (vận đơn)

## WMS System API
- `GET /health`
- `GET /inventory/:sku` → `{sku, name, available, price}` | 404
- `POST /inventory/reserve` `{orderId, sku, quantity}` → `{reserved:true, available, price}` | 404 | 409
- `POST /inventory/release` `{orderId}` → `{released: n}`
- `GET /reservations/:orderId` → danh sách giữ hàng

## CRM System API
- `GET /health`
- `GET /customers/:id` → `{id, name, points}` | 404
- `POST /loyalty/points` `{customerId, orderId, points}` → `{added:true, points}` (trùng đơn → `{added:false}`)
- `GET /loyalty/orders/:orderId` → dòng điểm của đơn | 404
- Quy ước điểm: **1000đ = 1 điểm** (hướng dẫn không quy định công thức).

## TMS System API
- `GET /health`
- `POST /shipments` `{orderId, customerId, address}` → 201 `{shipmentId:"SHP-<orderId>", status:"PENDING_PICKUP"}` (trùng → 200)
- `GET /shipments/:orderId` → vận đơn | 404

## Endpoint kiểm thử (chỉ khi `ALLOW_TEST_ENDPOINTS=true`, tắt ở môi trường thật)
- `POST /test/pause-consumer`, `POST /test/resume-consumer` (CRM, cho TC05)
- `POST /test/replay-last-event` (CRM, cho TC06)
