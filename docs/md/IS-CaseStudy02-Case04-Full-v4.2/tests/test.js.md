<!-- Nguồn trong zip: tests/test.js -->

```javascript
// Kiểm thử tự động Case Study 02 (chạy trên máy host, hệ thống chạy trên Docker).
// Cách dùng:  cd tests  ->  npm install  ->  node test.js
// Yêu cầu: docker compose đã up ở thư mục infra, Gateway ở http://localhost:8080.
// Tự động: TC00 (JWT), TC01, TC02, TC03, TC04, TC05, TC06, TC08 + kiểm tra Rate Limiting.
// TC07 (broker ngừng) làm bằng tay theo docs/test-report/TEST-REPORT.md.
const { Client } = require('pg');

const GATEWAY = 'http://localhost:8080';
const RABBIT_MGMT = 'http://localhost:15672/api/queues/%2F/crm.order-created';
const RABBIT_AUTH = 'Basic ' + Buffer.from('caseuser:casepass_local').toString('base64');
const PG = { host: 'localhost', port: 5433, user: 'caseuser', password: 'casepass_local' };

let pass = 0;
let fail = 0;
function check(name, cond, detail = '') {
  if (cond) { pass++; console.log(`  [PASS] ${name}`); }
  else { fail++; console.log(`  [FAIL] ${name} ${detail}`); }
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function api(method, path, body) {
  const headers = { 'Content-Type': 'application/json' };
  if (TOKEN) headers.Authorization = 'Bearer ' + TOKEN;
  const res = await fetch(GATEWAY + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  return { status: res.status, data };
}

// Goi khong kem token (dung cho TC00: kiem tra gateway chan request khong token).
async function apiNoAuth(method, path, body, extraHeaders = {}) {
  const res = await fetch(GATEWAY + path, {
    method,
    headers: { 'Content-Type': 'application/json', ...extraHeaders },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  return { status: res.status, data };
}

// JWT (Case Study 03, muc 3.2): dang nhap 1 lan lay token, gan vao moi request.
let TOKEN = '';
async function login() {
  const user = process.env.AUTH_ADMIN_USER || 'admin';
  const pass = process.env.AUTH_ADMIN_PASSWORD || 'admin123';
  const res = await fetch(GATEWAY + '/api/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username: user, password: pass }),
  });
  const data = await res.json().catch(() => ({}));
  if (res.status !== 200 || !data.token) throw new Error('Khong dang nhap duoc, kiem tra auth-service');
  TOKEN = data.token;
}

async function resetDb() {
  const seeds = {
    wms_db: `TRUNCATE inventory, reservations, processed_events RESTART IDENTITY CASCADE;
             INSERT INTO inventory(sku,name,available,price) VALUES
             ('SKU-001','Ao thun nam',20,150000),('SKU-002','Quan jean',5,80000);`,
    crm_db: `TRUNCATE customers, loyalty_ledger, reversed_orders, processed_events RESTART IDENTITY CASCADE;
             INSERT INTO customers(id,name,points) VALUES ('CUS-001','Nguyen Van A',0);`,
    tms_db: `TRUNCATE shipments, cancelled_orders, processed_events RESTART IDENTITY CASCADE;`,
    order_db: `TRUNCATE orders, processed_events RESTART IDENTITY CASCADE;`,
  };
  for (const [db, sql] of Object.entries(seeds)) {
    const c = new Client({ ...PG, database: db });
    await c.connect();
    await c.query(sql);
    await c.end();
  }
}

async function waitForOrder(orderId, timeoutMs = 15000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    const r = await api('GET', `/api/orders/${orderId}`);
    if (r.status === 200 && (r.data.status === 'CONFIRMED' || r.data.status === 'FAILED')) return r.data;
    await sleep(500);
  }
  const r = await api('GET', `/api/orders/${orderId}`);
  return r.data;
}

async function queueMessages(timeoutMs = 5000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    const res = await fetch(RABBIT_MGMT, { headers: { Authorization: RABBIT_AUTH } });
    if (res.ok) {
      const q = await res.json();
      const count = (q.messages_ready !== undefined ? q.messages_ready : q.messages) || 0;
      if (count > 0) return count;
    }
    await sleep(500);
  }
  return 0;
}

(async () => {
  console.log('=== Kiem thu Case Study 02 ===');
  console.log('Buoc 0: reset du lieu ve trang thai ban dau');
  await resetDb();

  let r;
  console.log('TC00: JWT - khong token thi 401, token sai thi 401, dang nhap sai thi 401');
  r = await apiNoAuth('GET', '/api/wms/inventory/SKU-001');
  check('TC00 khong token -> 401', r.status === 401, `nhan ${r.status}`);
  r = await apiNoAuth('GET', '/api/wms/inventory/SKU-001', null, { Authorization: 'Bearer token-sai' });
  check('TC00 token sai -> 401', r.status === 401, `nhan ${r.status}`);
  r = await apiNoAuth('POST', '/api/auth/login', { username: 'admin', password: 'sai-mat-khau' });
  check('TC00 dang nhap sai mat khau -> 401', r.status === 401, `nhan ${r.status}`);
  await login();
  r = await api('GET', '/api/wms/inventory/SKU-001');
  check('TC00 token dung -> 200', r.status === 200, `nhan ${r.status}`);

  console.log('TC01: Tao don thanh cong (du hang, request hop le)');
  r = await api('POST', '/api/orders/', { customerId: 'CUS-001', items: [{ sku: 'SKU-001', quantity: 2 }] });
  check('TC01 tra 202 Accepted', r.status === 202, `nhan ${r.status}`);
  const orderId = r.data.orderId;
  check('TC01 co orderId', typeof orderId === 'string' && orderId.startsWith('ORD-'));
  const done = await waitForOrder(orderId);
  check('TC01 don CONFIRMED (ca 3 consumer xong)', done.status === 'CONFIRMED', `nhan ${done.status}`);
  r = await api('GET', '/api/wms/inventory/SKU-001');
  check('TC01 WMS tru ton kho 20 -> 18', r.data.available === 18, `nhan ${r.data.available}`);
  r = await api('GET', '/api/crm/customers/CUS-001');
  check('TC01 CRM cong 300 diem (300000/1000)', r.data.points === 300, `nhan ${r.data.points}`);
  r = await api('GET', `/api/tms/shipments/${orderId}`);
  check('TC01 TMS tao van don PENDING_PICKUP', r.data.status === 'PENDING_PICKUP', `nhan ${r.data.status}`);

  console.log('TC02: Het hang -> 409, khong phat su kien');
  r = await api('POST', '/api/orders/', { customerId: 'CUS-001', items: [{ sku: 'SKU-001', quantity: 999 }] });
  check('TC02 tra 409 Conflict', r.status === 409, `nhan ${r.status}`);
  check('TC02 ma loi INSUFFICIENT_STOCK', r.data.error === 'INSUFFICIENT_STOCK');
  r = await api('GET', '/api/wms/inventory/SKU-001');
  check('TC02 ton kho khong doi (18)', r.data.available === 18, `nhan ${r.data.available}`);

  console.log('TC03: Du lieu khong hop le -> 400');
  r = await api('POST', '/api/orders/', {});
  check('TC03 thieu customerId -> 400', r.status === 400, `nhan ${r.status}`);
  r = await api('POST', '/api/orders/', { customerId: 'CUS-001', items: [] });
  check('TC03 items rong -> 400', r.status === 400, `nhan ${r.status}`);

  console.log('TC04: SKU khong ton tai -> 404, khong phat su kien');
  r = await api('POST', '/api/orders/', { customerId: 'CUS-001', items: [{ sku: 'SKU-XXX', quantity: 1 }] });
  check('TC04 tra 404', r.status === 404, `nhan ${r.status}`);

  console.log('TC05: CRM consumer tam dung -> message giu lai, khong mat, khong cong diem 2 lan');
  await api('POST', '/api/crm/test/pause-consumer');
  r = await api('POST', '/api/orders/', { customerId: 'CUS-001', items: [{ sku: 'SKU-002', quantity: 1 }] });
  check('TC05 don van duoc tiep nhan (202)', r.status === 202, `nhan ${r.status}`);
  const orderId5 = r.data.orderId;
  await sleep(3000);
  const waiting = await queueMessages();
  check('TC05 message CRM nam lai trong queue', waiting > 0, `queue co ${waiting} message`);
  r = await api('GET', '/api/crm/customers/CUS-001');
  const pointsBefore = r.data.points;
  check('TC05 chua cong diem khi consumer dung', pointsBefore === 300, `nhan ${pointsBefore}`);
  await api('POST', '/api/crm/test/resume-consumer');
  const done5 = await waitForOrder(orderId5);
  r = await api('GET', '/api/crm/customers/CUS-001');
  check('TC05 consumer chay lai thi cong diem (300 -> 380)', r.data.points === 380, `nhan ${r.data.points}`);
  check('TC05 don CONFIRMED sau khi consumer chay lai', done5.status === 'CONFIRMED', `nhan ${done5.status}`);

  console.log('TC06: Phat lai eventId da xu ly -> khong tru kho/cong diem/tao van don lan 2');
  r = await api('POST', '/api/crm/test/replay-last-event');
  check('TC06 replay duoc chap nhan', r.status === 200, `nhan ${r.status}`);
  await sleep(3000);
  r = await api('GET', '/api/crm/customers/CUS-001');
  check('TC06 diem khong doi (380)', r.data.points === 380, `nhan ${r.data.points}`);
  r = await api('GET', '/api/wms/inventory/SKU-002');
  check('TC06 ton kho SKU-002 khong doi (4)', r.data.available === 4, `nhan ${r.data.available}`);

  console.log('TC08: 25 don dong thoi (ton kho 20) -> khong ban vuot, khong am');
  await resetDb();
  await sleep(5000); // cho rate limit hoi phuc truoc dot burst
  const results = await Promise.all(
    Array.from({ length: 25 }, () => api('POST', '/api/orders/', { customerId: 'CUS-001', items: [{ sku: 'SKU-001', quantity: 1 }] }))
  );
  const ok202 = results.filter((x) => x.status === 202).length;
  const err409 = results.filter((x) => x.status === 409).length;
  const err429 = results.filter((x) => x.status === 429).length;
  check('TC08 dung 20 don 202', ok202 === 20, `nhan ${ok202}`);
  check('TC08 5 don con lai 409', err409 === 5, `nhan ${err409}`);
  check('TC08 khong don nao bi 429', err429 === 0, `nhan ${err429}`);
  await sleep(6000); // cho consumer xu ly het
  r = await api('GET', '/api/wms/inventory/SKU-001');
  check('TC08 ton kho ve dung 0', r.data.available === 0, `nhan ${r.data.available}`);
  const c = new Client({ ...PG, database: 'wms_db' });
  await c.connect();
  const neg = await c.query('SELECT COUNT(*)::int AS n FROM inventory WHERE available < 0');
  await c.end();
  check('TC08 khong co ton kho am', neg.rows[0].n === 0);

  console.log('Rate Limiting: burst 150 request -> co 429');
  await sleep(5000);
  const burst = await Promise.all(Array.from({ length: 150 }, () => api('GET', '/api/wms/health')));
  const n429 = burst.filter((x) => x.status === 429).length;
  check('Rate limit tra 429 khi vuot 100 req/phut', n429 > 0, `nhan ${n429} lan 429`);

  console.log(`\n=== Ket qua: ${pass} PASS / ${fail} FAIL ===`);
  console.log('Luu y: TC07 (broker ngung) lam bang tay theo docs/test-report/TEST-REPORT.md');
  process.exit(fail === 0 ? 0 : 1);
})().catch((err) => {
  console.error('Loi kiem thu:', err.message);
  process.exit(1);
});
```
