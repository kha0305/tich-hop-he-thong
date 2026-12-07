<!-- Nguồn trong zip: services/crm-system/server.js -->

```javascript
// CRM System API: quản lý khách hàng và điểm thưởng.
// - API đồng bộ: tra cứu khách hàng, cộng điểm.
// - Consumer bất đồng bộ: cộng điểm khi nhận order.created (idempotent),
//   thu hồi điểm khi nhận order.failed (saga compensation).
const express = require('express');
const { Pool } = require('pg');
const amqp = require('amqplib');
const { v4: uuidv4 } = require('uuid');

const PORT = process.env.PORT || 3002;
const EXCHANGE = 'retail.events';
const DLX = 'retail.dlx';
const QUEUE_CREATED = 'crm.order-created';
const QUEUE_FAILED = 'crm.order-failed';
const MAX_RETRY = 3;
const TEST_ENDPOINTS = process.env.ALLOW_TEST_ENDPOINTS === 'true';

const pool = new Pool({
  host: process.env.PGHOST || 'localhost',
  user: process.env.PGUSER || 'caseuser',
  password: process.env.PGPASSWORD || 'casepass_local',
  database: process.env.PGDATABASE || 'crm_db',
});

function log(level, correlationId, message) {
  const ts = new Date().toISOString();
  console.log(`[${ts}] [crm-system] [${level}] [${correlationId || '-'}] ${message}`);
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
  const tag = await ch.consume(queue, async (msg) => {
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
  return tag.consumerTag;
}

// Cộng điểm, chống cộng trùng nhờ UNIQUE(order_id) trên sổ điểm.
async function addPoints(customerId, orderId, points, correlationId) {
  const client = await pool.connect();
  try {
    await client.query('BEGIN');
    const ins = await client.query(
      'INSERT INTO loyalty_ledger(customer_id, order_id, points) VALUES ($1, $2, $3) ON CONFLICT (order_id) DO NOTHING RETURNING id',
      [customerId, orderId, points]
    );
    if (ins.rowCount === 0) {
      await client.query('ROLLBACK');
      return { added: false };
    }
    const u = await client.query('UPDATE customers SET points = points + $1 WHERE id = $2 RETURNING points', [points, customerId]);
    if (u.rowCount === 0) {
      await client.query('ROLLBACK');
      throw new Error('CUSTOMER_NOT_FOUND');
    }
    await client.query('COMMIT');
    log('info', correlationId, `Đã cộng ${points} điểm cho ${customerId} (đơn ${orderId}), tổng ${u.rows[0].points}`);
    return { added: true, points: u.rows[0].points };
  } catch (err) {
    await client.query('ROLLBACK');
    throw err;
  } finally {
    client.release();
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
  res.json({ service: 'crm-system', status: 'ok' });
});

app.get('/customers/:id', async (req, res) => {
  const r = await pool.query('SELECT id, name, points FROM customers WHERE id = $1', [req.params.id]);
  if (r.rowCount === 0) return res.status(404).json({ error: 'CUSTOMER_NOT_FOUND' });
  res.json(r.rows[0]);
});

app.post('/loyalty/points', async (req, res) => {
  const { customerId, orderId, points } = req.body || {};
  if (!customerId || !orderId || !Number.isInteger(points) || points < 0) {
    return res.status(400).json({ error: 'INVALID_REQUEST' });
  }
  try {
    const r = await addPoints(customerId, orderId, points, '-');
    res.json(r.added ? { added: true, points: r.points } : { added: false, note: 'DUPLICATE_ORDER' });
  } catch (err) {
    if (err.message === 'CUSTOMER_NOT_FOUND') return res.status(404).json({ error: 'CUSTOMER_NOT_FOUND' });
    log('error', '-', `Lỗi cộng điểm: ${err.message}`);
    res.status(500).json({ error: 'INTERNAL_ERROR' });
  }
});

// Tra cứu dòng điểm của một đơn (phục vụ GET /orders/:id của order-process).
app.get('/loyalty/orders/:orderId', async (req, res) => {
  const r = await pool.query('SELECT customer_id, order_id, points FROM loyalty_ledger WHERE order_id = $1', [req.params.orderId]);
  if (r.rowCount === 0) return res.status(404).json({ error: 'NOT_FOUND' });
  res.json(r.rows[0]);
});

let ch = null;
let createdTag = null;
let lastEvent = null; // sự kiện order.created gần nhất, dùng cho endpoint replay (TC06)

async function startCreatedConsumer() {
  createdTag = await consumeReliable(ch, QUEUE_CREATED, async (event, headers, correlationId) => {
    const { data } = event;
    lastEvent = event;
    // Chống race 2 chiều với saga: đơn đã bị thu hồi thì không cộng điểm nữa.
    const rev = await pool.query('SELECT 1 FROM reversed_orders WHERE order_id = $1', [data.orderId]);
    if (rev.rowCount > 0) {
      log('warn', correlationId, `Đơn ${data.orderId} đã bị thu hồi điểm, bỏ qua cộng điểm`);
      return;
    }
    const points = Math.floor(data.totalAmount / 1000); // quy ước: 1000đ = 1 điểm
    await addPoints(data.customerId, data.orderId, points, correlationId);
  });
}

async function setupBroker() {
  const conn = await amqp.connect(process.env.RABBITMQ_URL || 'amqp://caseuser:casepass_local@localhost:5672');
  ch = await conn.createChannel();
  await ch.assertExchange(EXCHANGE, 'topic', { durable: true });
  await ch.assertExchange(DLX, 'direct', { durable: true });
  for (const q of [QUEUE_CREATED, QUEUE_FAILED]) {
    await ch.assertQueue(q, { durable: true, arguments: { 'x-dead-letter-exchange': DLX } });
    await ch.assertQueue(q + '.dlq', { durable: true });
    await ch.bindQueue(q + '.dlq', DLX, q);
  }
  await ch.bindQueue(QUEUE_CREATED, EXCHANGE, 'order.created');
  await ch.bindQueue(QUEUE_FAILED, EXCHANGE, 'order.failed');

  await startCreatedConsumer();

  // Saga compensation: thu hồi điểm khi đơn thất bại.
  await consumeReliable(ch, QUEUE_FAILED, async (event, headers, correlationId) => {
    const { data } = event;
    const led = await pool.query('SELECT customer_id, points FROM loyalty_ledger WHERE order_id = $1', [data.orderId]);
    if (led.rowCount > 0) {
      await pool.query('UPDATE customers SET points = GREATEST(points - $1, 0) WHERE id = $2', [led.rows[0].points, led.rows[0].customer_id]);
      log('info', correlationId, `Đã thu hồi ${led.rows[0].points} điểm của đơn ${data.orderId} (lý do: ${data.reason})`);
    } else {
      log('info', correlationId, `Đơn ${data.orderId} chưa cộng điểm, chỉ ghi nhận thu hồi`);
    }
    await pool.query('INSERT INTO reversed_orders(order_id) VALUES ($1) ON CONFLICT DO NOTHING', [data.orderId]);
  });
  log('info', '-', `Đã nối RabbitMQ, exchange ${EXCHANGE} sẵn sàng`);
}

// Endpoint kiểm thử, chỉ bật khi ALLOW_TEST_ENDPOINTS=true (phục vụ TC05/TC06).
if (TEST_ENDPOINTS) {
  // TC05: tạm dừng consumer để mô phỏng consumer chết, message nằm lại trong queue.
  app.post('/test/pause-consumer', async (req, res) => {
    if (createdTag) {
      await ch.cancel(createdTag);
      createdTag = null;
      log('warn', '-', 'Đã TẠM DỪNG consumer crm.order-created (kiểm thử TC05)');
    }
    res.json({ ok: true, paused: true });
  });
  app.post('/test/resume-consumer', async (req, res) => {
    if (!createdTag) {
      await startCreatedConsumer();
      log('info', '-', 'Đã CHẠY LẠI consumer crm.order-created (kiểm thử TC05)');
    }
    res.json({ ok: true, resumed: true });
  });
  // TC06: phát lại sự kiện gần nhất với đúng eventId cũ để kiểm tra idempotency.
  app.post('/test/replay-last-event', async (req, res) => {
    if (!lastEvent) return res.status(404).json({ error: 'NO_EVENT_YET' });
    ch.publish(EXCHANGE, 'order.created', Buffer.from(JSON.stringify(lastEvent)), {
      persistent: true,
      headers: { correlationId: lastEvent.correlationId },
    });
    log('warn', lastEvent.correlationId, `Đã phát lại sự kiện ${lastEvent.eventId} (kiểm thử TC06)`);
    res.json({ ok: true, replayed: lastEvent.eventId });
  });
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
  await waitFor(async () => { await pool.query('SELECT 1'); }, 'PostgreSQL crm_db');
  await waitFor(setupBroker, 'RabbitMQ');
  app.listen(PORT, '0.0.0.0', () => log('info', '-', `CRM System API lắng nghe ở cổng ${PORT}`));
})().catch((err) => {
  console.error(`[crm-system] Khởi động thất bại: ${err.message}`);
  process.exit(1);
});
```
