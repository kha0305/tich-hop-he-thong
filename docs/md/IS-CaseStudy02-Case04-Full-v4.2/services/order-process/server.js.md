<!-- Nguồn trong zip: services/order-process/server.js -->

```javascript
// Order Process API: điều phối quy trình tạo đơn hàng (Process API).
// Bước 1-3: nhận request từ Experience API (qua Gateway).
// Bước 4: giữ hàng ĐỒNG BỘ qua WMS System API (conditional update, chống bán vượt).
// Bước 5: publish sự kiện order.created vào RabbitMQ (bất đồng bộ) + trả 202 ngay.
// Bước 6: các consumer WMS/CRM/TMS tự xử lý; đơn FAILED thì phát order.failed (saga).
const express = require('express');
const { Pool } = require('pg');
const amqp = require('amqplib');
const { v4: uuidv4 } = require('uuid');

const PORT = process.env.PORT || 3004;
const EXCHANGE = 'retail.events';
const DLX = 'retail.dlx';
const QUEUE_FAILED = 'order.order-failed';
const WMS_URL = process.env.WMS_URL || 'http://localhost:3001';
const CRM_URL = process.env.CRM_URL || 'http://localhost:3002';
const TMS_URL = process.env.TMS_URL || 'http://localhost:3003';
const MAX_RETRY = 3;

const pool = new Pool({
  host: process.env.PGHOST || 'localhost',
  user: process.env.PGUSER || 'caseuser',
  password: process.env.PGPASSWORD || 'casepass_local',
  database: process.env.PGDATABASE || 'order_db',
});

function log(level, correlationId, message) {
  const ts = new Date().toISOString();
  console.log(`[${ts}] [order-process] [${level}] [${correlationId || '-'}] ${message}`);
}

async function alreadyProcessed(eventId) {
  const r = await pool.query(
    'SELECT 1 FROM processed_events WHERE event_id = $1',
    [eventId]
  );
  return r.rowCount > 0;
}

// Chi goi sau khi handler chay thanh cong (xem consumeReliable). Ghi nhan
// truoc khi xu ly se lam lan thu lai bi coi la trung va khong bao gio vao
// DLQ (PROJECT_MEM.md §15, da sua o §17).
async function markProcessed(eventId) {
  await pool.query(
    'INSERT INTO processed_events(event_id) VALUES ($1) ON CONFLICT DO NOTHING',
    [eventId]
  );
}

// NOTE: bảng processed_events của order_db chưa có trong init SQL.
// Tạo ở đây cho chắc chắn (idempotent).
async function ensureTables() {
  await pool.query(`CREATE TABLE IF NOT EXISTS processed_events (
    event_id TEXT PRIMARY KEY, processed_at TIMESTAMPTZ NOT NULL DEFAULT now())`);
}

async function consumeReliable(ch, queue, handler) {
  await ch.consume(queue, async (msg) => {
    if (!msg) return;
    const headers = (msg.properties && msg.properties.headers) || {};
    const correlationId = headers['correlationId'] || '-';
    try {
      const event = JSON.parse(msg.content.toString());
      if (await alreadyProcessed(event.eventId)) {
        log('warn', correlationId, `Sự kiện ${event.eventId} đã xử lý rồi, bỏ qua (idempotent)`);
        ch.ack(msg);
        return;
      }
      await handler(event, headers, correlationId);
      await markProcessed(event.eventId);
      ch.ack(msg);
    } catch (err) {
      const retry = headers['x-retry'] || 0;
      if (retry < MAX_RETRY) {
        // Thu lai chi gui ve dung queue cua consumer nay (default exchange),
        // khong phat lai len topic exchange de tranh gui trung sang cac
        // service khac (lam WMS bao order.failed oan, lam phinh so retry).
        ch.publish('', queue, msg.content, {
          persistent: true,
          headers: { ...headers, 'x-retry': retry + 1 },
        });
        log('warn', correlationId, `Lỗi xử lý, thử lại lần ${retry + 1}/${MAX_RETRY}: ${err.message}`);
      } else {
        ch.publish(DLX, queue, msg.content, { persistent: true, headers });
        log('error', correlationId, `Quá ${MAX_RETRY} lần thử, đã đẩy vào DLQ ${queue}.dlq: ${err.message}`);
      }
      ch.ack(msg);
    }
  });
}

// Token noi bo de goi WMS: tu ky JWT (role service), dung chung secret
// voi auth-service. WMS kiem tra token nay nhu moi token khac.
let cachedServiceToken = null;
let cachedServiceTokenExp = 0;
function serviceToken() {
  const now = Math.floor(Date.now() / 1000);
  if (cachedServiceToken && cachedServiceTokenExp - now > 60) return cachedServiceToken;
  const token = jwt.sign({ sub: 'order-process', role: 'service' }, JWT_SECRET, { expiresIn: 3600 });
  cachedServiceToken = token;
  cachedServiceTokenExp = now + 3600;
  return token;
}

async function fetchJson(url, options = {}, timeoutMs = 5000) {
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, {
      ...options,
      headers: { ...(options.headers || {}), Authorization: 'Bearer ' + serviceToken() },
      signal: ctrl.signal,
    });
    const body = await res.json().catch(() => ({}));
    return { status: res.status, body };
  } finally {
    clearTimeout(t);
  }
}

const jwt = require('jsonwebtoken');
const JWT_SECRET = process.env.JWT_SECRET || 'dev-secret-change-me';

// Kiem tra JWT tren moi request (Case Study 03, muc 3.2). Gateway da chan
// o cong vao, service tu kiem tra lai de goi thang vao service cung phai
// co token. Chi /health la cong khai.
function requireAuth(req, res, next) {
  if (req.path === '/health') return next();
  const h = req.headers.authorization || '';
  const token = h.startsWith('Bearer ') ? h.slice(7) : '';
  if (!token) return res.status(401).json({ error: 'MISSING_TOKEN' });
  try {
    req.user = jwt.verify(token, JWT_SECRET);
    next();
  } catch (err) {
    return res.status(401).json({ error: err.name === 'TokenExpiredError' ? 'TOKEN_EXPIRED' : 'INVALID_TOKEN' });
  }
}

const app = express();
app.use(express.json());
app.use(requireAuth);

app.get('/health', (req, res) => {
  res.json({ service: 'order-process', status: 'ok' });
});

// Thống kê chỉ đọc, phục vụ Dashboard giám sát (Case Study 04).
// Đặt trước route '/:id' để '/stats' không bị hiểu là mã đơn hàng.
app.get('/stats', async (req, res) => {
  try {
    const byStatus = await pool.query(
      "SELECT status, COUNT(*)::int AS count FROM orders GROUP BY status"
    );
    const perMinute = await pool.query(
      `SELECT to_char(date_trunc('minute', created_at), 'HH24:MI') AS minute,
              COUNT(*)::int AS count
       FROM orders WHERE created_at >= now() - interval '15 minutes'
       GROUP BY 1 ORDER BY 1`
    );
    const total = await pool.query('SELECT COUNT(*)::int AS count FROM orders');
    res.json({
      total: total.rows[0].count,
      byStatus: Object.fromEntries(byStatus.rows.map((r) => [r.status, r.count])),
      perMinute: perMinute.rows,
    });
  } catch (err) {
    log('error', '-', `Lỗi lấy thống kê: ${err.message}`);
    res.status(500).json({ error: 'INTERNAL_ERROR' });
  }
});

// Tạo đơn hàng: bước 1-5 của Order Flow.
// Qua Gateway: POST /api/orders/ -> Nginx cắt tiền tố -> POST /
// Gọi trực tiếp: POST /orders
app.post(['/', '/orders'], async (req, res) => {
  const correlationId = uuidv4();
  const { customerId, items, shippingAddress } = req.body || {};
  const validItems = Array.isArray(items) && items.length > 0 &&
    items.every((it) => it && typeof it.sku === 'string' && Number.isInteger(it.quantity) && it.quantity > 0);
  if (!customerId || !validItems) {
    return res.status(400).json({ error: 'INVALID_REQUEST', note: 'Thiếu customerId hoặc items không hợp lệ' });
  }

  const orderId = 'ORD-' + Date.now() + '-' + Math.floor(Math.random() * 9000 + 1000);
  const reserved = [];
  try {
    // Bước 4: giữ hàng đồng bộ từng SKU. Thất bại ở SKU nào -> nhả các SKU đã giữ.
    let totalAmount = 0;
    const orderItems = [];
    for (const it of items) {
      const r = await fetchJson(`${WMS_URL}/inventory/reserve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ orderId, sku: it.sku, quantity: it.quantity }),
      });
      if (r.status === 404) {
        await fetchJson(`${WMS_URL}/inventory/release`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ orderId }),
        });
        return res.status(404).json({ error: 'SKU_NOT_FOUND', sku: it.sku });
      }
      if (r.status === 409 || r.status !== 200) {
        await fetchJson(`${WMS_URL}/inventory/release`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ orderId }),
        });
        return res.status(409).json({ error: 'INSUFFICIENT_STOCK', sku: it.sku });
      }
      reserved.push(it.sku);
      totalAmount += r.body.price * it.quantity;
      orderItems.push({ sku: it.sku, quantity: it.quantity, unitPrice: r.body.price });
    }

    await pool.query(
      'INSERT INTO orders(order_id, customer_id, items, total_amount, status, correlation_id) VALUES ($1,$2,$3,$4,$5,$6)',
      [orderId, customerId, JSON.stringify(orderItems), totalAmount, 'PROCESSING', correlationId]
    );

    // Bước 5: publish order.created (publisher confirm) rồi trả 202 ngay.
    const event = {
      eventId: uuidv4(),
      eventType: 'order.created',
      occurredAt: new Date().toISOString(),
      correlationId,
      data: { orderId, customerId, items: orderItems, totalAmount, shippingAddress: shippingAddress || null },
    };
    try {
      await new Promise((resolve, reject) => {
        pubChannel.publish(EXCHANGE, 'order.created', Buffer.from(JSON.stringify(event)),
          { persistent: true, headers: { correlationId } },
          (err) => (err ? reject(err) : resolve()));
      });
    } catch (err) {
      // TC07: broker lỗi -> không báo thành công giả: đánh FAILED, nhả hàng, trả 503.
      await pool.query("UPDATE orders SET status = 'FAILED' WHERE order_id = $1", [orderId]);
      await fetchJson(`${WMS_URL}/inventory/release`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ orderId }),
      });
      log('error', correlationId, `Không publish được sự kiện, đơn ${orderId} đánh FAILED: ${err.message}`);
      return res.status(503).json({ error: 'BROKER_UNAVAILABLE', note: 'Đã nhả hàng đã giữ' });
    }

    log('info', correlationId, `Đã tạo đơn ${orderId} (${totalAmount}đ), publish order.created, trả 202`);
    res.status(202).json({ orderId, status: 'PROCESSING', totalAmount, correlationId });
  } catch (err) {
    log('error', correlationId, `Lỗi tạo đơn: ${err.message}`);
    res.status(500).json({ error: 'INTERNAL_ERROR' });
  }
});

// Tra cứu đơn + trạng thái tổng hợp từ 3 System API (không đọc trực tiếp DB của họ).
// Qua Gateway: GET /api/orders/:id -> Nginx cắt tiền tố -> GET /:id
// Gọi trực tiếp: GET /orders/:id
app.get(['/orders/:id', '/:id'], async (req, res) => {
  const o = await pool.query('SELECT order_id, customer_id, items, total_amount, status, correlation_id, created_at FROM orders WHERE order_id = $1', [req.params.id]);
  if (o.rowCount === 0) return res.status(404).json({ error: 'ORDER_NOT_FOUND' });
  const order = o.rows[0];
  const [wms, crm, tms] = await Promise.allSettled([
    fetchJson(`${WMS_URL}/reservations/${order.order_id}`),
    fetchJson(`${CRM_URL}/loyalty/orders/${order.order_id}`),
    fetchJson(`${TMS_URL}/shipments/${order.order_id}`),
  ]);
  const reservation = wms.status === 'fulfilled' && wms.value.status === 200 ? wms.value.body : null;
  const pointsRow = crm.status === 'fulfilled' && crm.value.status === 200 ? crm.value.body : null;
  const shipment = tms.status === 'fulfilled' && tms.value.status === 200 ? tms.value.body : null;
  // Trạng thái suy ra: FAILED nếu đơn bị đánh dấu; CONFIRMED khi cả 3 khâu xong.
  let derived = order.status;
  if (order.status === 'PROCESSING' && reservation && pointsRow && shipment) {
    const confirmed = reservation.every((r) => r.status === 'CONFIRMED');
    if (confirmed && shipment.status === 'PENDING_PICKUP') derived = 'CONFIRMED';
  }
  res.json({
    orderId: order.order_id,
    customerId: order.customer_id,
    items: order.items,
    totalAmount: order.total_amount,
    status: derived,
    correlationId: order.correlation_id,
    createdAt: order.created_at,
    wms: reservation,
    crm: pointsRow ? { points: pointsRow.points } : null,
    tms: shipment,
  });
});

// Test endpoint TC08: ban N don dong thoi, dem 202/409, kiem tra ton kho cuoi.
// Qua Gateway: POST /api/test/burst-orders (them location /api/test/ trong nginx.conf).
if (process.env.ALLOW_TEST_ENDPOINTS === 'true') {
  app.post(['/test/burst-orders', '/burst-orders'], async (req, res) => {
    const count = Math.min(Math.max(parseInt(req.body?.count, 10) || 25, 1), 50);
    const sku = req.body?.sku || 'SKU-001';
    const wmsPool = new Pool({
      host: process.env.PGHOST || 'localhost',
      user: process.env.PGUSER || 'caseuser',
      password: process.env.PGPASSWORD || 'casepass_local',
      database: 'wms_db',
    });
    try {
      await wmsPool.query('UPDATE inventory SET available = 20 WHERE sku = $1', [sku]);
      await wmsPool.query('DELETE FROM reservations');
      const body = JSON.stringify({ customerId: 'CUS-001', items: [{ sku, quantity: 1 }] });
      const results = await Promise.all(Array.from({ length: count }, () =>
        fetchJson(`http://localhost:${PORT}/orders`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' }, body,
        }, 15000).then((r) => r.status).catch(() => 'ERR')
      ));
      const accepted202 = results.filter((s) => s === 202).length;
      const rejected409 = results.filter((s) => s === 409).length;
      const other = count - accepted202 - rejected409;
      await new Promise((r) => setTimeout(r, 6000)); // cho consumer xu ly xong
      const stock = await wmsPool.query('SELECT available FROM inventory WHERE sku = $1', [sku]);
      const finalStock = stock.rows[0] ? stock.rows[0].available : null;
      res.json({ sent: count, accepted202, rejected409, other, finalStock,
        ok: other === 0 && finalStock === 0 && accepted202 + rejected409 === count });
    } catch (err) {
      res.status(500).json({ error: 'INTERNAL_ERROR', note: err.message });
    } finally {
      await wmsPool.end().catch(() => {});
    }
  });
}

let pubChannel = null;

async function setupBroker() {
  const conn = await amqp.connect(process.env.RABBITMQ_URL || 'amqp://caseuser:casepass_local@localhost:5672');
  const ch = await conn.createChannel();
  await ch.assertExchange(EXCHANGE, 'topic', { durable: true });
  await ch.assertExchange(DLX, 'direct', { durable: true });
  await ch.assertQueue(QUEUE_FAILED, { durable: true, arguments: { 'x-dead-letter-exchange': DLX } });
  await ch.assertQueue(QUEUE_FAILED + '.dlq', { durable: true });
  await ch.bindQueue(QUEUE_FAILED, EXCHANGE, 'order.failed');
  await ch.bindQueue(QUEUE_FAILED + '.dlq', DLX, QUEUE_FAILED);
  pubChannel = await conn.createConfirmChannel();

  // Nhận order.failed (do WMS phát khi không thấy giữ hàng) -> đánh đơn FAILED.
  await consumeReliable(ch, QUEUE_FAILED, async (event, headers, correlationId) => {
    const { data } = event;
    await pool.query("UPDATE orders SET status = 'FAILED' WHERE order_id = $1", [data.orderId]);
    log('error', correlationId, `Đơn ${data.orderId} chuyển FAILED (lý do: ${data.reason})`);
  });
  log('info', '-', `Đã nối RabbitMQ, exchange ${EXCHANGE} sẵn sàng`);
}

async function waitFor(check, name) {
  for (let i = 1; i <= 10; i++) {
    try {
      await check();
      log('info', '-', `Đã nối ${name}`);
      return;
    } catch (err) {
      log('warn', '-', `Chờ ${name} (${i}/10): ${err.message}`);
      await new Promise((r) => setTimeout(r, 3000));
    }
  }
  throw new Error(`Không nối được ${name} sau 10 lần thử`);
}

(async () => {
  await waitFor(async () => { await pool.query('SELECT 1'); }, 'PostgreSQL order_db');
  await waitFor(ensureTables, 'bảng order_db');
  await waitFor(setupBroker, 'RabbitMQ');
  app.listen(PORT, '0.0.0.0', () => log('info', '-', `Order Process API lắng nghe ở cổng ${PORT}`));
})().catch((err) => {
  console.error(`[order-process] Khởi động thất bại: ${err.message}`);
  process.exit(1);
});
```
