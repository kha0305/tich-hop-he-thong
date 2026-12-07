<!-- Nguồn trong zip: services/dashboard/server.js -->

```javascript
// Dashboard giám sát tập trung (Case Study 04): theo dõi sức khỏe hệ thống
// và kích hoạt các kịch bản kiểm thử từ giao diện web (cổng 3000).
// Nguyên tắc: chỉ đọc số liệu từ các service, không sửa dữ liệu nghiệp vụ.
// Mọi nguồn dữ liệu đều có thể lỗi (service sập, Docker không đọc được...),
// dashboard phải hiển thị trạng thái đó thay vì tự sập theo.
const express = require('express');
const http = require('http');
const path = require('path');

const PORT = process.env.PORT || 3000;
const GATEWAY_URL = process.env.GATEWAY_URL || 'http://localhost:8080';
const WMS_URL = process.env.WMS_URL || 'http://localhost:3001';
const CRM_URL = process.env.CRM_URL || 'http://localhost:3002';
const TMS_URL = process.env.TMS_URL || 'http://localhost:3003';
const ORDER_URL = process.env.ORDER_URL || 'http://localhost:3004';
const RABBITMQ_API = process.env.RABBITMQ_API || 'http://localhost:15672/api';
const RABBITMQ_USER = process.env.RABBITMQ_USER || 'caseuser';
const RABBITMQ_PASSWORD = process.env.RABBITMQ_PASSWORD || 'casepass_local';
const DOCKER_SOCKET = process.env.DOCKER_SOCKET || '/var/run/docker.sock';
const AI_SERVICE_URL = process.env.AI_SERVICE_URL || '';
const TMS_CONTAINER = process.env.TMS_CONTAINER || 'cs02-tms';
const GATEWAY_CONTAINER = process.env.GATEWAY_CONTAINER || 'cs02-gateway';
const REFRESH_MS = parseInt(process.env.REFRESH_MS, 10) || 3000;
const AUTH_ADMIN_USER = process.env.AUTH_ADMIN_USER || 'admin';
const AUTH_ADMIN_PASSWORD = process.env.AUTH_ADMIN_PASSWORD || 'admin123';

// JWT (Case Study 03, muc 3.2): dashboard dang nhap 1 lan lay token roi
// gan vao cac cuoc goi toi gateway/service. Token het han (401) thi dang
// nhap lai 1 lan roi thu lai. Cac cuoc goi song song dung chung 1 lan
// dang nhap nho loginPromise.
let cachedToken = null;
let loginPromise = null;
async function doLogin() {
  const r = await fetchJson(`${GATEWAY_URL}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username: AUTH_ADMIN_USER, password: AUTH_ADMIN_PASSWORD }),
  }, 5000);
  if (r.status !== 200 || !r.body.token) throw new Error('Khong dang nhap duoc vao gateway');
  cachedToken = r.body.token;
  return cachedToken;
}
async function getToken() {
  if (cachedToken) return cachedToken;
  if (!loginPromise) {
    loginPromise = doLogin().catch((err) => { loginPromise = null; throw err; });
  }
  return loginPromise;
}

// Goi API can token (stats, tao don, tra cuu kho, AI convert...).
// /health khong can token nen van dung fetchJson thuong.
async function fetchAuthJson(url, options = {}, timeoutMs = 5000) {
  const token = await getToken();
  const headers = { ...(options.headers || {}), Authorization: 'Bearer ' + token };
  let r = await fetchJson(url, { ...options, headers }, timeoutMs);
  if (r.status === 401) {
    cachedToken = null;
    loginPromise = null;
    const fresh = await getToken();
    r = await fetchJson(url, { ...options, headers: { ...(options.headers || {}), Authorization: 'Bearer ' + fresh } }, timeoutMs);
  }
  return r;
}

const SERVICES = [
  { key: 'wms', name: 'WMS System API', url: WMS_URL },
  { key: 'crm', name: 'CRM System API', url: CRM_URL },
  { key: 'tms', name: 'TMS System API', url: TMS_URL },
  { key: 'order', name: 'Order Process API', url: ORDER_URL },
];

function log(level, message) {
  const ts = new Date().toISOString();
  console.log(`[${ts}] [dashboard] [${level}] [-] ${message}`);
}

async function fetchJson(url, options = {}, timeoutMs = 5000) {
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, { ...options, signal: ctrl.signal });
    const text = await res.text();
    let body = {};
    try { body = text ? JSON.parse(text) : {}; } catch { body = { raw: text }; }
    return { status: res.status, body };
  } finally {
    clearTimeout(t);
  }
}

// Gọi Docker Engine API qua unix socket. Không dùng thư viện ngoài.
function dockerRequest(method, apiPath, payload) {
  return new Promise((resolve, reject) => {
    const data = payload ? JSON.stringify(payload) : null;
    const req = http.request({
      socketPath: DOCKER_SOCKET,
      path: apiPath,
      method,
      headers: data
        ? { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(data) }
        : {},
    }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => {
        const text = Buffer.concat(chunks).toString();
        let body = {};
        try { body = text ? JSON.parse(text) : {}; } catch { body = { raw: text }; }
        resolve({ status: res.statusCode, body });
      });
    });
    req.on('error', reject);
    req.setTimeout(30000, () => req.destroy(new Error('Docker API timeout')));
    if (data) req.write(data);
    req.end();
  });
}

function rabbitAuth() {
  return 'Basic ' + Buffer.from(`${RABBITMQ_USER}:${RABBITMQ_PASSWORD}`).toString('base64');
}

async function rabbitApi(apiPath, method = 'GET', payload) {
  return fetchJson(`${RABBITMQ_API}${apiPath}`, {
    method,
    headers: {
      Authorization: rabbitAuth(),
      'Content-Type': 'application/json',
    },
    body: payload ? JSON.stringify(payload) : undefined,
  }, 5000);
}

// --- Thu thập số liệu -------------------------------------------------------

async function collectContainers() {
  try {
    const list = await dockerRequest('GET', '/containers/json?all=1');
    if (list.status !== 200) throw new Error(`Docker API trả ${list.status}`);
    const ours = (Array.isArray(list.body) ? list.body : [])
      .filter((c) => (c.Names || []).some((n) => n.replace(/^\//, '').startsWith('cs02-')));
    const details = await Promise.all(ours.map(async (c) => {
      const name = (c.Names[0] || '').replace(/^\//, '');
      let health = null;
      let startedAt = null;
      try {
        const insp = await dockerRequest('GET', `/containers/${c.Id}/json`);
        health = insp.body?.State?.Health?.Status || null;
        startedAt = insp.body?.State?.StartedAt || null;
      } catch { /* inspect lỗi thì vẫn giữ thông tin từ list */ }
      return {
        name,
        image: c.Image,
        state: c.State, // running | exited | created...
        status: c.Status,
        health, // healthy | unhealthy | starting | null (không có healthcheck)
        startedAt,
      };
    }));
    details.sort((a, b) => a.name.localeCompare(b.name));
    return { available: true, items: details };
  } catch (err) {
    return { available: false, error: err.message, items: [] };
  }
}

async function collectServices() {
  const checks = await Promise.all(SERVICES.map(async (s) => {
    const started = Date.now();
    try {
      const r = await fetchJson(`${s.url}/health`, {}, 2000);
      return { key: s.key, name: s.name, up: r.status === 200, ms: Date.now() - started };
    } catch {
      return { key: s.key, name: s.name, up: false, ms: Date.now() - started };
    }
  }));
  return checks;
}

async function collectGateway() {
  const started = Date.now();
  try {
    const r = await fetchJson(`${GATEWAY_URL}/api/wms/health`, {}, 3000);
    // 429 nghĩa là Gateway vẫn sống nhưng đang chặn do rate limit, không tính là sập.
    const up = r.status === 200 || r.status === 429;
    return { up, limited: r.status === 429, ms: Date.now() - started, status: r.status };
  } catch (err) {
    return { up: false, ms: Date.now() - started, error: err.message };
  }
}

async function collectQueues() {
  try {
    const r = await rabbitApi('/queues');
    if (r.status !== 200) throw new Error(`RabbitMQ API trả ${r.status}`);
    const items = (Array.isArray(r.body) ? r.body : []).map((q) => ({
      name: q.name,
      ready: q.messages_ready || 0,
      unacked: q.messages_unacknowledged || 0,
      total: q.messages || 0,
      consumers: q.consumers || 0,
      isDlq: q.name.endsWith('.dlq'),
    }));
    items.sort((a, b) => a.name.localeCompare(b.name));
    return { available: true, items };
  } catch (err) {
    return { available: false, error: err.message, items: [] };
  }
}

async function collectStats() {
  const stats = { orders: null, inventory: {}, points: null };
  try {
    const r = await fetchAuthJson(`${ORDER_URL}/stats`, {}, 3000);
    if (r.status === 200) stats.orders = r.body;
  } catch { /* để null, giao diện hiển thị chưa có số liệu */ }
  for (const sku of ['SKU-001', 'SKU-002']) {
    try {
      const r = await fetchAuthJson(`${WMS_URL}/inventory/${sku}`, {}, 2000);
      if (r.status === 200) stats.inventory[sku] = r.body.available;
    } catch { /* bỏ qua */ }
  }
  try {
    const r = await fetchAuthJson(`${CRM_URL}/customers/CUS-001`, {}, 2000);
    if (r.status === 200) stats.points = r.body.points;
  } catch { /* bỏ qua */ }
  return stats;
}

async function collectSnapshot() {
  const [containers, services, gateway, queues, stats] = await Promise.all([
    collectContainers(),
    collectServices(),
    collectGateway(),
    collectQueues(),
    collectStats(),
  ]);
  return { timestamp: new Date().toISOString(), containers, services, gateway, queues, stats };
}

// --- Web server --------------------------------------------------------------

const app = express();
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

app.get('/health', (req, res) => {
  res.json({ service: 'dashboard', status: 'ok' });
});

app.get('/api/health', async (req, res) => {
  res.json(await collectSnapshot());
});

// Luồng Server-Sent Events: đẩy snapshot mới mỗi REFRESH_MS.
app.get('/api/events', async (req, res) => {
  res.writeHead(200, {
    'Content-Type': 'text/event-stream',
    'Cache-Control': 'no-cache',
    Connection: 'keep-alive',
  });
  const send = async () => {
    try {
      const snap = await collectSnapshot();
      res.write(`data: ${JSON.stringify(snap)}\n\n`);
    } catch (err) {
      log('error', `Lỗi đẩy SSE: ${err.message}`);
    }
  };
  await send();
  const timer = setInterval(send, REFRESH_MS);
  req.on('close', () => clearInterval(timer));
});

// Kịch bản 1: tạo đơn hàng qua Gateway rồi chờ trạng thái cuối.
app.post('/api/scenarios/create-order', async (req, res) => {
  const body = {
    customerId: req.body?.customerId || 'CUS-001',
    items: req.body?.items || [{ sku: 'SKU-001', quantity: 2 }],
  };
  try {
    const sent = await fetchAuthJson(`${GATEWAY_URL}/api/orders/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }, 10000);
    if (sent.status !== 202) {
      return res.json({ ok: false, sent: { status: sent.status, body: sent.body } });
    }
    const orderId = sent.body.orderId;
    let final = null;
    for (let i = 0; i < 6; i++) {
      await new Promise((r) => setTimeout(r, 1000));
      try {
        const check = await fetchAuthJson(`${GATEWAY_URL}/api/orders/${orderId}`, {}, 10000);
        if (check.status === 200) {
          final = check.body;
          if (final.status === 'CONFIRMED' || final.status === 'FAILED') break;
        }
      } catch (err) {
        // Hỏi trạng thái lỗi (vd: TMS đang dừng nên hỏi qua gateway bị
        // timeout) thì hỏi lại, không báo lỗi cả đơn: đơn đã tạo xong
        // (202) và đang kẹt ở PROCESSING, giữ lại trạng thái thấy lần
        // trước để hiển thị thay vì trả 502 "This operation was aborted".
        log('warn', `Kịch bản 1: lần hỏi ${i + 1} lỗi (${err.message}), hỏi lại`);
      }
    }
    log('info', `Kịch bản 1: đơn ${orderId} -> ${final ? final.status : 'không rõ'}`);
    res.json({ ok: true, sent: { status: 202, orderId, totalAmount: sent.body.totalAmount }, final });
  } catch (err) {
    log('error', 'Kịch bản 1 lỗi: ' + err.message);
    res.status(502).json({ ok: false, error: err.message });
  }
});

// Kịch bản 2: gửi dồn N request tra cứu kho để xem Rate Limiting (429).
app.post('/api/scenarios/spam-stock', async (req, res) => {
  const count = Math.min(Math.max(parseInt(req.body?.count, 10) || 50, 1), 100);
  const started = Date.now();
  const results = await Promise.all(Array.from({ length: count }, () =>
    fetchAuthJson(`${GATEWAY_URL}/api/wms/inventory/SKU-001`, {}, 10000)
      .then((r) => r.status)
      .catch(() => 'ERR')
  ));
  const ok200 = results.filter((s) => s === 200).length;
  const tooMany429 = results.filter((s) => s === 429).length;
  const other = count - ok200 - tooMany429;
  log('info', `Kịch bản 2: ${count} request -> 200: ${ok200}, 429: ${tooMany429}, khác: ${other}`);
  res.json({ ok: true, sent: count, ok200, tooMany429, other, durationMs: Date.now() - started });
});

// Kịch bản 3a: dừng container TMS để mô phỏng dịch vụ sập.
app.post('/api/scenarios/tms-down', async (req, res) => {
  try {
    const r = await dockerRequest('POST', `/containers/${TMS_CONTAINER}/stop?t=5`);
    if (r.status === 204 || r.status === 304) {
      log('warn', 'Kịch bản 3: đã dừng container TMS');
      return res.json({ ok: true, action: 'stopped', container: TMS_CONTAINER });
    }
    return res.status(502).json({ ok: false, error: `Docker API trả ${r.status}` });
  } catch (err) {
    res.status(502).json({ ok: false, error: `Không gọi được Docker: ${err.message}` });
  }
});

// Kịch bản 3b: bật lại TMS rồi nạp lại cấu hình Nginx
// (Nginx giữ IP cũ của container sau khi restart nên cần reload, xem PROJECT_MEM mục 9).
app.post('/api/scenarios/tms-up', async (req, res) => {
  try {
    const r = await dockerRequest('POST', `/containers/${TMS_CONTAINER}/start`);
    if (r.status !== 204 && r.status !== 304) {
      return res.status(502).json({ ok: false, error: `Docker API trả ${r.status} khi bật TMS` });
    }
    await new Promise((r2) => setTimeout(r2, 2000));
    let gatewayReloaded = false;
    try {
      const exec = await dockerRequest('POST', `/containers/${GATEWAY_CONTAINER}/exec`, {
        AttachStdout: true, AttachStderr: true, Cmd: ['nginx', '-s', 'reload'],
      });
      if (exec.body && exec.body.Id) {
        await dockerRequest('POST', `/exec/${exec.body.Id}/start`, { Detach: true, Tty: false });
        gatewayReloaded = true;
      }
    } catch (err) {
      log('warn', `Không reload được Nginx: ${err.message}`);
    }
    log('info', `Kịch bản 3: đã bật lại TMS (reload Nginx: ${gatewayReloaded})`);
    res.json({ ok: true, action: 'started', container: TMS_CONTAINER, gatewayReloaded });
  } catch (err) {
    res.status(502).json({ ok: false, error: `Không gọi được Docker: ${err.message}` });
  }
});

// Xem nội dung message trong DLQ (đọc thử, không xóa khỏi hàng đợi).
app.post('/api/scenarios/dlq-peek', async (req, res) => {
  const queue = req.body?.queue;
  const count = Math.min(Math.max(parseInt(req.body?.count, 10) || 5, 1), 10);
  if (!queue || !queue.endsWith('.dlq')) {
    return res.status(400).json({ ok: false, error: 'Chỉ xem được hàng đợi DLQ (tên kết thúc bằng .dlq)' });
  }
  try {
    const r = await rabbitApi(`/queues/%2F/${encodeURIComponent(queue)}/get`, 'POST', {
      count, ackmode: 'ack_requeue_true', encoding: 'auto', truncate: 50000,
    });
    if (r.status !== 200) return res.status(502).json({ ok: false, error: `RabbitMQ API trả ${r.status}` });
    const messages = (Array.isArray(r.body) ? r.body : []).map((m) => ({
      payload: m.payload,
      redelivered: m.redelivered,
    }));
    res.json({ ok: true, queue, messages });
  } catch (err) {
    res.status(502).json({ ok: false, error: err.message });
  }
});

// Kịch bản 4: chuyển đổi dữ liệu POS cũ qua AI Service (cổng 3005).
// Nếu AI Service chưa được cấu hình (AI_SERVICE_URL trống) thì trả 503.
app.post('/api/scenarios/ai-convert', async (req, res) => {
  if (!AI_SERVICE_URL) {
    return res.status(503).json({
      ok: false,
      error: 'AI_SERVICE_NOT_READY',
      note: 'AI Service chưa được triển khai. Đây là bước tiếp theo sau Dashboard (AI Data Mapping).',
    });
  }
  try {
    const r = await fetchAuthJson(`${AI_SERVICE_URL}/convert`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ input: req.body?.input || '' }),
    }, 150000);
    res.json({ ok: r.status === 200, status: r.status, result: r.body });
  } catch (err) {
    res.status(502).json({ ok: false, error: err.message });
  }
});

app.listen(PORT, '0.0.0.0', () => {
  log('info', `Dashboard lắng nghe ở cổng ${PORT} (mở http://localhost:${PORT})`);
});
```
