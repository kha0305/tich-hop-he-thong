<!-- Nguồn trong zip: services/tms-system/server.js -->

```javascript
// TMS System API: quản lý vận đơn giao hàng.
// - API đồng bộ: tạo vận đơn, tra cứu vận đơn.
// - Consumer bất đồng bộ: tạo vận đơn khi nhận order.created (idempotent),
//   hủy vận đơn khi nhận order.failed (saga compensation).
const express = require('express');
const { Pool } = require('pg');
const amqp = require('amqplib');

const PORT = process.env.PORT || 3003;
const EXCHANGE = 'retail.events';
const DLX = 'retail.dlx';
const QUEUE_CREATED = 'tms.order-created';
const QUEUE_FAILED = 'tms.order-failed';
const MAX_RETRY = 3;

const pool = new Pool({
  host: process.env.PGHOST || 'localhost',
  user: process.env.PGUSER || 'caseuser',
  password: process.env.PGPASSWORD || 'casepass_local',
  database: process.env.PGDATABASE || 'tms_db',
});

function log(level, correlationId, message) {
  const ts = new Date().toISOString();
  console.log(`[${ts}] [tms-system] [${level}] [${correlationId || '-'}] ${message}`);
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

// Tạo vận đơn, chống tạo trùng nhờ UNIQUE(order_id).
async function createShipment(orderId, customerId, address, correlationId) {
  const r = await pool.query(
    `INSERT INTO shipments(order_id, customer_id, address, status)
     VALUES ($1, $2, $3, 'PENDING_PICKUP')
     ON CONFLICT (order_id) DO NOTHING RETURNING id, status`,
    [orderId, customerId, address]
  );
  if (r.rowCount === 0) {
    const e = await pool.query('SELECT id, status FROM shipments WHERE order_id = $1', [orderId]);
    return { created: false, shipmentId: e.rows[0].id, status: e.rows[0].status };
  }
  log('info', correlationId, `Đã tạo vận đơn SHP-${orderId} cho đơn ${orderId}`);
  return { created: true, shipmentId: r.rows[0].id, status: r.rows[0].status };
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
  res.json({ service: 'tms-system', status: 'ok' });
});

app.post('/shipments', async (req, res) => {
  const { orderId, customerId, address } = req.body || {};
  if (!orderId || !customerId || !address) return res.status(400).json({ error: 'INVALID_REQUEST' });
  try {
    const r = await createShipment(orderId, customerId, address, '-');
    res.status(r.created ? 201 : 200).json({ shipmentId: `SHP-${orderId}`, ...r });
  } catch (err) {
    log('error', '-', `Lỗi tạo vận đơn: ${err.message}`);
    res.status(500).json({ error: 'INTERNAL_ERROR' });
  }
});

app.get('/shipments/:orderId', async (req, res) => {
  const cleanId = (req.params.orderId || '').replace(/^SHP-/, '');
  const r = await pool.query('SELECT id, order_id, customer_id, address, status FROM shipments WHERE order_id = $1', [cleanId]);
  if (r.rowCount === 0) return res.status(404).json({ error: 'NOT_FOUND' });
  const s = r.rows[0];
  res.json({ shipmentId: `SHP-${s.order_id}`, orderId: s.order_id, customerId: s.customer_id, address: s.address, status: s.status });
});

async function setupBroker() {
  const conn = await amqp.connect(process.env.RABBITMQ_URL || 'amqp://caseuser:casepass_local@localhost:5672');
  const ch = await conn.createChannel();
  await ch.assertExchange(EXCHANGE, 'topic', { durable: true });
  await ch.assertExchange(DLX, 'direct', { durable: true });
  for (const q of [QUEUE_CREATED, QUEUE_FAILED]) {
    await ch.assertQueue(q, { durable: true, arguments: { 'x-dead-letter-exchange': DLX } });
    await ch.assertQueue(q + '.dlq', { durable: true });
    await ch.bindQueue(q + '.dlq', DLX, q);
  }
  await ch.bindQueue(QUEUE_CREATED, EXCHANGE, 'order.created');
  await ch.bindQueue(QUEUE_FAILED, EXCHANGE, 'order.failed');

  await consumeReliable(ch, QUEUE_CREATED, async (event, headers, correlationId) => {
    const { data } = event;
    // Chống race 2 chiều với saga: đơn đã bị hủy thì không tạo vận đơn nữa.
    const cancelled = await pool.query('SELECT 1 FROM cancelled_orders WHERE order_id = $1', [data.orderId]);
    if (cancelled.rowCount > 0) {
      log('warn', correlationId, `Đơn ${data.orderId} đã bị hủy vận đơn, bỏ qua tạo vận đơn`);
      return;
    }
    await createShipment(data.orderId, data.customerId, data.shippingAddress || 'Chưa có địa chỉ', correlationId);
  });

  // Saga compensation: hủy vận đơn khi đơn thất bại.
  await consumeReliable(ch, QUEUE_FAILED, async (event, headers, correlationId) => {
    const { data } = event;
    const u = await pool.query("UPDATE shipments SET status = 'CANCELLED' WHERE order_id = $1 AND status <> 'CANCELLED'", [data.orderId]);
    if (u.rowCount > 0) {
      log('info', correlationId, `Đã hủy vận đơn của đơn ${data.orderId} (lý do: ${data.reason})`);
    } else {
      log('info', correlationId, `Đơn ${data.orderId} chưa có vận đơn, chỉ ghi nhận hủy`);
    }
    await pool.query('INSERT INTO cancelled_orders(order_id) VALUES ($1) ON CONFLICT DO NOTHING', [data.orderId]);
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
  await waitFor(async () => { await pool.query('SELECT 1'); }, 'PostgreSQL tms_db');
  await waitFor(setupBroker, 'RabbitMQ');
  app.listen(PORT, '0.0.0.0', () => log('info', '-', `TMS System API lắng nghe ở cổng ${PORT}`));
})().catch((err) => {
  console.error(`[tms-system] Khởi động thất bại: ${err.message}`);
  process.exit(1);
});
```
