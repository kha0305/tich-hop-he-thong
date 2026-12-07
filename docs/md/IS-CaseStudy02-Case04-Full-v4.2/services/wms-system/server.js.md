<!-- Nguồn trong zip: services/wms-system/server.js -->

```javascript
// WMS System API: quản lý tồn kho kho trung tâm.
// - API đồng bộ: tra cứu tồn kho, giữ hàng (reserve), nhả hàng (release).
// - Consumer bất đồng bộ: xác nhận giữ hàng khi nhận sự kiện order.created.
const express = require('express');
const { Pool } = require('pg');
const amqp = require('amqplib');

const PORT = process.env.PORT || 3001;
const EXCHANGE = 'retail.events';
const DLX = 'retail.dlx';
const QUEUE = 'wms.order-created';
const MAX_RETRY = 3;

const pool = new Pool({
  host: process.env.PGHOST || 'localhost',
  user: process.env.PGUSER || 'caseuser',
  password: process.env.PGPASSWORD || 'casepass_local',
  database: process.env.PGDATABASE || 'wms_db',
});

function log(level, correlationId, message) {
  const ts = new Date().toISOString();
  console.log(`[${ts}] [wms-system] [${level}] [${correlationId || '-'}] ${message}`);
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

// Consumer có retry giới hạn rồi đẩy vào Dead Letter Queue, không lặp vô hạn.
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
  res.json({ service: 'wms-system', status: 'ok' });
});

// Tra cứu tồn kho theo SKU (đồng bộ).
app.get('/inventory/:sku', async (req, res) => {
  const r = await pool.query('SELECT sku, name, available, price FROM inventory WHERE sku = $1', [req.params.sku]);
  if (r.rowCount === 0) return res.status(404).json({ error: 'SKU_NOT_FOUND' });
  res.json(r.rows[0]);
});

// Giữ hàng đồng bộ: trừ tồn kho dạng conditional update nên không bao giờ bán vượt.
// Dùng cho bước 4 của Order Flow (thay cho kiểm tra rồi trừ sau, vốn bị race).
app.post('/inventory/reserve', async (req, res) => {
  const { orderId, sku, quantity } = req.body || {};
  if (!orderId || !sku || !Number.isInteger(quantity) || quantity <= 0) {
    return res.status(400).json({ error: 'INVALID_REQUEST' });
  }
  const client = await pool.connect();
  try {
    await client.query('BEGIN');
    const u = await client.query(
      'UPDATE inventory SET available = available - $1 WHERE sku = $2 AND available >= $1 RETURNING available, price',
      [quantity, sku]
    );
    if (u.rowCount === 0) {
      const exists = await client.query('SELECT 1 FROM inventory WHERE sku = $1', [sku]);
      await client.query('ROLLBACK');
      if (exists.rowCount === 0) return res.status(404).json({ error: 'SKU_NOT_FOUND', sku });
      return res.status(409).json({ error: 'INSUFFICIENT_STOCK', sku });
    }
    await client.query(
      "INSERT INTO reservations(order_id, sku, quantity, status) VALUES ($1, $2, $3, 'RESERVED')",
      [orderId, sku, quantity]
    );
    await client.query('COMMIT');
    log('info', '-', `Đã giữ ${quantity} x ${sku} cho đơn ${orderId}, còn lại ${u.rows[0].available}`);
    res.json({ reserved: true, sku, quantity, available: u.rows[0].available, price: u.rows[0].price });
  } catch (err) {
    await client.query('ROLLBACK');
    log('error', '-', `Lỗi giữ hàng: ${err.message}`);
    res.status(500).json({ error: 'INTERNAL_ERROR' });
  } finally {
    client.release();
  }
});

// Nhả hàng đã giữ (khi đơn thất bại sau bước giữ hàng).
app.post('/inventory/release', async (req, res) => {
  const { orderId } = req.body || {};
  if (!orderId) return res.status(400).json({ error: 'INVALID_REQUEST' });
  const client = await pool.connect();
  try {
    await client.query('BEGIN');
    const r = await client.query(
      "SELECT sku, quantity FROM reservations WHERE order_id = $1 AND status = 'RESERVED'",
      [orderId]
    );
    for (const row of r.rows) {
      await client.query('UPDATE inventory SET available = available + $1 WHERE sku = $2', [row.quantity, row.sku]);
    }
    await client.query("UPDATE reservations SET status = 'RELEASED' WHERE order_id = $1 AND status = 'RESERVED'", [orderId]);
    await client.query('COMMIT');
    log('info', '-', `Đã nhả ${r.rowCount} dòng giữ hàng của đơn ${orderId}`);
    res.json({ released: r.rowCount });
  } catch (err) {
    await client.query('ROLLBACK');
    log('error', '-', `Lỗi nhả hàng: ${err.message}`);
    res.status(500).json({ error: 'INTERNAL_ERROR' });
  } finally {
    client.release();
  }
});

// Tra cứu các dòng giữ hàng của một đơn (phục vụ GET /orders/:id của order-process).
app.get('/reservations/:orderId', async (req, res) => {
  const r = await pool.query('SELECT order_id, sku, quantity, status FROM reservations WHERE order_id = $1', [req.params.orderId]);
  res.json(r.rows);
});

let pubChannel = null;

async function setupBroker() {
  const conn = await amqp.connect(process.env.RABBITMQ_URL || 'amqp://caseuser:casepass_local@localhost:5672');
  const ch = await conn.createChannel();
  await ch.assertExchange(EXCHANGE, 'topic', { durable: true });
  await ch.assertExchange(DLX, 'direct', { durable: true });
  await ch.assertQueue(QUEUE, { durable: true, arguments: { 'x-dead-letter-exchange': DLX } });
  await ch.assertQueue(QUEUE + '.dlq', { durable: true });
  await ch.bindQueue(QUEUE, EXCHANGE, 'order.created');
  await ch.bindQueue(QUEUE + '.dlq', DLX, QUEUE);
  pubChannel = await conn.createConfirmChannel();

  await consumeReliable(ch, QUEUE, async (event, headers, correlationId) => {
    const { data } = event;
    const r = await pool.query(
      "UPDATE reservations SET status = 'CONFIRMED' WHERE order_id = $1 AND status = 'RESERVED'",
      [data.orderId]
    );
    if (r.rowCount === 0) {
      // Lưới an toàn saga: không thấy dòng giữ hàng -> báo đơn thất bại để CRM/TMS thu hồi.
      const failed = {
        eventId: require('uuid').v4(),
        eventType: 'order.failed',
        occurredAt: new Date().toISOString(),
        correlationId,
        data: { orderId: data.orderId, reason: 'RESERVATION_NOT_FOUND' },
      };
      await new Promise((resolve, reject) => {
        pubChannel.publish(EXCHANGE, 'order.failed', Buffer.from(JSON.stringify(failed)),
          { persistent: true, headers: { correlationId } }, (err) => (err ? reject(err) : resolve()));
      });
      log('error', correlationId, `Không thấy giữ hàng của đơn ${data.orderId}, đã phát order.failed`);
      return;
    }
    log('info', correlationId, `Đã xác nhận trừ kho cho đơn ${data.orderId} (${r.rowCount} dòng)`);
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
  await waitFor(async () => { await pool.query('SELECT 1'); }, 'PostgreSQL wms_db');
  await waitFor(setupBroker, 'RabbitMQ');
  app.listen(PORT, '0.0.0.0', () => log('info', '-', `WMS System API lắng nghe ở cổng ${PORT}`));
})().catch((err) => {
  console.error(`[wms-system] Khởi động thất bại: ${err.message}`);
  process.exit(1);
});
```
