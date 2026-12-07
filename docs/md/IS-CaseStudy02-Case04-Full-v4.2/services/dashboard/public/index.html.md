<!-- Nguồn trong zip: services/dashboard/public/index.html -->

```html
<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SI Monitoring Dashboard — Case Study 04</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: "Segoe UI", Arial, sans-serif; background: #f2f4f8; color: #1c2430; }
  header { background: #16324f; color: #fff; padding: 16px 24px; display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between; }
  header h1 { margin: 0; font-size: 22px; }
  header p { margin: 4px 0 0; font-size: 13px; color: #b9c9d8; }
  .pill { display: inline-block; padding: 5px 12px; border-radius: 20px; font-size: 13px; font-weight: 600; background: #555; color: #fff; }
  .pill.ok { background: #1e8e3e; }
  .pill.bad { background: #c62828; }
  main { max-width: 1180px; margin: 0 auto; padding: 16px 20px 40px; }
  section { background: #fff; border: 1px solid #dbe2ea; border-radius: 10px; padding: 16px 18px; margin-bottom: 16px; }
  h2 { margin: 0 0 4px; font-size: 17px; }
  .hint { margin: 0 0 12px; font-size: 13px; color: #5a6b7d; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 10px; }
  .card { border: 1px solid #dbe2ea; border-radius: 8px; padding: 12px; }
  .card .name { font-weight: 700; font-size: 14px; }
  .card .sub { font-size: 12px; color: #5a6b7d; margin-top: 4px; word-break: break-word; }
  .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; vertical-align: middle; }
  .dot.green { background: #1e8e3e; }
  .dot.red { background: #c62828; }
  .dot.gray { background: #9aa5b1; }
  .dot.amber { background: #e6a200; }
  .stat { text-align: center; }
  .stat .num { font-size: 26px; font-weight: 700; }
  .stat .lbl { font-size: 12px; color: #5a6b7d; margin-top: 2px; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { text-align: left; padding: 7px 8px; border-bottom: 1px solid #e6ebf0; }
  th { background: #f2f4f8; }
  tr.dlq-alert td { background: #fdecea; }
  .badge-dlq { display: inline-block; background: #c62828; color: #fff; font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 10px; margin-left: 6px; }
  button { background: #16324f; color: #fff; border: none; border-radius: 6px; padding: 9px 14px; font-size: 13px; font-weight: 600; cursor: pointer; }
  button:hover { background: #1e4569; }
  button:disabled { background: #9aa5b1; cursor: wait; }
  button.danger { background: #c62828; }
  button.danger:hover { background: #a91f1f; }
  button.small { padding: 5px 10px; font-size: 12px; }
  .result { margin-top: 10px; font-size: 13px; background: #f2f4f8; border-radius: 6px; padding: 10px; min-height: 20px; white-space: pre-wrap; word-break: break-word; }
  .bar { display: flex; height: 18px; border-radius: 4px; overflow: hidden; margin-top: 8px; background: #e6ebf0; }
  .bar .ok { background: #1e8e3e; }
  .bar .bad { background: #c62828; }
  textarea { width: 100%; min-height: 80px; font-family: Consolas, monospace; font-size: 13px; padding: 8px; border: 1px solid #dbe2ea; border-radius: 6px; }
  #log { list-style: none; margin: 0; padding: 0; font-size: 13px; max-height: 260px; overflow-y: auto; }
  #log li { padding: 5px 0; border-bottom: 1px solid #eef1f4; }
  #log .time { color: #5a6b7d; margin-right: 8px; }
  .notice { background: #fff4d6; border: 1px solid #e6c87a; border-radius: 6px; padding: 10px 12px; font-size: 13px; }
  canvas { width: 100%; height: 180px; }
</style>
</head>
<body>
<header>
  <div>
    <h1>SI Monitoring Dashboard</h1>
    <p>Case Study 04 — Tích hợp hệ thống bán lẻ đa kênh (Omnichannel Retail Integration)</p>
  </div>
  <div>
    <span id="conn" class="pill">Đang kết nối...</span>
    <span id="clock" style="margin-left: 10px; font-size: 13px;"></span>
  </div>
</header>
<main>

  <section>
    <h2>Sức khỏe hệ thống (Kịch bản 5)</h2>
    <p class="hint">Trạng thái container đọc qua Docker, kiểm tra API gọi trực tiếp tới từng service. Tự động cập nhật mỗi 3 giây.</p>
    <div id="dockerNotice"></div>
    <div id="containers" class="grid"></div>
    <div id="services" class="grid" style="margin-top: 10px;"></div>
  </section>

  <section>
    <h2>Số liệu nhanh và lưu lượng đơn hàng</h2>
    <p class="hint">Biểu đồ đếm đơn hàng tạo mới mỗi phút trong 15 phút gần nhất.</p>
    <div class="grid" style="margin-bottom: 12px;">
      <div class="card stat"><div class="num" id="stProcessing">-</div><div class="lbl">Đơn PROCESSING</div></div>
      <div class="card stat"><div class="num" id="stConfirmed">-</div><div class="lbl">Đơn CONFIRMED</div></div>
      <div class="card stat"><div class="num" id="stFailed">-</div><div class="lbl">Đơn FAILED</div></div>
      <div class="card stat"><div class="num" id="stSku1">-</div><div class="lbl">Tồn kho SKU-001</div></div>
      <div class="card stat"><div class="num" id="stSku2">-</div><div class="lbl">Tồn kho SKU-002</div></div>
      <div class="card stat"><div class="num" id="stPoints">-</div><div class="lbl">Điểm CUS-001</div></div>
    </div>
    <canvas id="chart" width="1000" height="180"></canvas>
    <p id="chartNote" class="hint" style="margin-top: 6px;"></p>
  </section>

  <section>
    <h2>Hàng đợi RabbitMQ</h2>
    <p class="hint">Hàng đợi DLQ (tên kết thúc bằng .dlq) đổi màu đỏ khi có message lỗi nằm lại. Bấm “Xem nội dung” để đọc thử message mà không xóa khỏi hàng đợi.</p>
    <div id="queueNotice"></div>
    <table>
      <thead><tr><th>Tên hàng đợi</th><th>Sẵn sàng</th><th>Chưa xác nhận</th><th>Tổng</th><th>Consumer</th><th></th></tr></thead>
      <tbody id="queues"></tbody>
    </table>
    <div id="dlqDetail" class="result" style="display: none;"></div>
  </section>

  <section>
    <h2>Kích hoạt kịch bản kiểm thử</h2>
    <p class="hint">Các nút bấm gửi request thật qua API Gateway, giống như chạy bằng Postman.</p>
    <div class="grid">
      <div class="card">
        <div class="name">Kịch bản 1 — Tạo đơn hàng thành công</div>
        <div class="sub">Tạo đơn mua 2 sản phẩm SKU-001 rồi chờ trạng thái cuối (CONFIRMED).</div>
        <p><button id="btnOrder">Chạy: Tạo đơn hàng</button></p>
        <div id="resOrder" class="result">Chưa chạy.</div>
      </div>
      <div class="card">
        <div class="name">Kịch bản 2 — Tra cứu kho và Rate Limiting</div>
        <div class="sub">Gửi dồn 50 request tra cứu kho. Mong đợi: khoảng 20 request đầu trả 200, phần còn lại trả 429.</div>
        <p><button id="btnSpam">Chạy: Gửi 50 request</button></p>
        <div id="resSpam" class="result">Chưa chạy.</div>
        <div id="spamBar" class="bar" style="display: none;"><div class="ok"></div><div class="bad"></div></div>
        <div class="sub">Lưu ý: sau khi chạy kịch bản này, nên chờ khoảng 1 phút rồi mới tạo đơn hàng, vì Gateway đang chặn IP của Dashboard.</div>
      </div>
      <div class="card">
        <div class="name">Kịch bản 3 — TMS sập và phục hồi</div>
        <div class="sub">Dừng container TMS, tạo đơn ở kịch bản 1 rồi xem hàng đợi tms.order-created tăng lên. Bấm “Bật lại TMS” để phục hồi (Dashboard tự nạp lại cấu hình Nginx).</div>
        <p>
          <button id="btnTmsDown" class="danger">Dừng TMS</button>
          <button id="btnTmsUp">Bật lại TMS</button>
        </p>
        <div id="resTms" class="result">Chưa chạy.</div>
      </div>
      <div class="card">
        <div class="name">Kịch bản 4 — AI chuyển đổi dữ liệu</div>
        <div class="sub">Dán dữ liệu POS cũ rồi bấm chuyển đổi. Mục này chạy được sau khi làm xong AI Service.</div>
        <textarea id="aiInput">{"MA_SP": "SKU123", "SOLUONG": 5, "GIABAN": 150000}</textarea>
        <p><button id="btnAi">AI chuyển đổi</button></p>
        <div id="resAi" class="result">Chưa chạy.</div>
      </div>
    </div>
  </section>

  <section>
    <h2>Nhật ký thao tác</h2>
    <ul id="log"></ul>
  </section>

</main>
<script>
const $ = (id) => document.getElementById(id);

function timeNow() {
  return new Date().toLocaleTimeString('vi-VN');
}

function addLog(text) {
  const li = document.createElement('li');
  const t = document.createElement('span');
  t.className = 'time';
  t.textContent = timeNow();
  li.appendChild(t);
  li.appendChild(document.createTextNode(text));
  const log = $('log');
  log.prepend(li);
  while (log.children.length > 50) log.removeChild(log.lastChild);
}

function setConn(ok) {
  const pill = $('conn');
  pill.textContent = ok ? 'Đã kết nối' : 'Mất kết nối';
  pill.className = 'pill ' + (ok ? 'ok' : 'bad');
}

function stateVi(state) {
  if (state === 'running') return 'Đang chạy';
  if (state === 'exited') return 'Đã dừng';
  if (state === 'created') return 'Đã tạo';
  if (state === 'restarting') return 'Đang khởi động lại';
  return state || 'Không rõ';
}

function healthVi(health) {
  if (health === 'healthy') return 'Khỏe';
  if (health === 'unhealthy') return 'Lỗi';
  if (health === 'starting') return 'Đang kiểm tra';
  return 'Không có kiểm tra';
}

function uptime(startedAt) {
  if (!startedAt) return '';
  const s = Math.floor((Date.now() - new Date(startedAt).getTime()) / 1000);
  if (s < 0) return '';
  if (s < 60) return 'Chạy được ' + s + ' giây';
  if (s < 3600) return 'Chạy được ' + Math.floor(s / 60) + ' phút';
  return 'Chạy được ' + Math.floor(s / 3600) + ' giờ ' + Math.floor((s % 3600) / 60) + ' phút';
}

function renderContainers(snap) {
  const box = $('containers');
  const note = $('dockerNotice');
  box.innerHTML = '';
  note.innerHTML = '';
  if (!snap.containers.available) {
    note.innerHTML = '<div class="notice">Không đọc được Docker (' + escapeHtml(snap.containers.error || '') + '). Khi chạy Dashboard bằng npm trên máy Windows thì phần này không xem được, vì Windows không có socket Docker. Chạy Dashboard trong Docker Compose thì xem được đầy đủ.</div>';
    return;
  }
  if (snap.containers.items.length === 0) {
    note.innerHTML = '<div class="notice">Không thấy container nào tên bắt đầu bằng cs02-. Hệ thống có thể chưa chạy.</div>';
    return;
  }
  snap.containers.items.forEach((c) => {
    const running = c.state === 'running';
    const bad = !running || c.health === 'unhealthy';
    const card = document.createElement('div');
    card.className = 'card';
    const dot = document.createElement('span');
    dot.className = 'dot ' + (bad ? 'red' : 'green');
    const name = document.createElement('div');
    name.className = 'name';
    name.appendChild(dot);
    name.appendChild(document.createTextNode(c.name));
    const sub = document.createElement('div');
    sub.className = 'sub';
    sub.textContent = stateVi(c.state) + ' — ' + healthVi(c.health) + (running ? ' — ' + uptime(c.startedAt) : '') + ' — ' + c.status;
    card.appendChild(name);
    card.appendChild(sub);
    box.appendChild(card);
  });
}

function renderServices(snap) {
  const box = $('services');
  box.innerHTML = '';
  const gw = document.createElement('div');
  gw.className = 'card';
  const gwDot = document.createElement('span');
  gwDot.className = 'dot ' + (snap.gateway.up ? (snap.gateway.limited ? 'amber' : 'green') : 'red');
  const gwName = document.createElement('div');
  gwName.className = 'name';
  gwName.appendChild(gwDot);
  gwName.appendChild(document.createTextNode('API Gateway (Nginx)'));
  const gwSub = document.createElement('div');
  gwSub.className = 'sub';
  gwSub.textContent = snap.gateway.up
    ? (snap.gateway.limited ? 'Đang sống nhưng bị giới hạn (429)' : 'Trả lời sau ' + snap.gateway.ms + ' ms')
    : 'Không trả lời';
  gw.appendChild(gwName);
  gw.appendChild(gwSub);
  box.appendChild(gw);
  snap.services.forEach((s) => {
    const card = document.createElement('div');
    card.className = 'card';
    const dot = document.createElement('span');
    dot.className = 'dot ' + (s.up ? 'green' : 'red');
    const name = document.createElement('div');
    name.className = 'name';
    name.appendChild(dot);
    name.appendChild(document.createTextNode(s.name));
    const sub = document.createElement('div');
    sub.className = 'sub';
    sub.textContent = s.up ? 'Trả lời sau ' + s.ms + ' ms' : 'Không trả lời';
    card.appendChild(name);
    card.appendChild(sub);
    box.appendChild(card);
  });
}

function renderStats(snap) {
  const o = snap.stats.orders;
  $('stProcessing').textContent = o ? (o.byStatus.PROCESSING || 0) : '-';
  $('stConfirmed').textContent = o ? (o.byStatus.CONFIRMED || 0) : '-';
  $('stFailed').textContent = o ? (o.byStatus.FAILED || 0) : '-';
  $('stSku1').textContent = snap.stats.inventory['SKU-001'] !== undefined ? snap.stats.inventory['SKU-001'] : '-';
  $('stSku2').textContent = snap.stats.inventory['SKU-002'] !== undefined ? snap.stats.inventory['SKU-002'] : '-';
  $('stPoints').textContent = snap.stats.points !== null && snap.stats.points !== undefined ? snap.stats.points : '-';
  drawChart(o ? o.perMinute : null);
}

function drawChart(perMinute) {
  const canvas = $('chart');
  const ctx = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;
  ctx.clearRect(0, 0, W, H);
  const note = $('chartNote');
  if (!perMinute || perMinute.length === 0) {
    note.textContent = 'Chưa có đơn hàng nào trong 15 phút gần nhất (hoặc chưa đọc được số liệu).';
    ctx.fillStyle = '#5a6b7d';
    ctx.font = '14px Segoe UI, Arial';
    ctx.fillText('Chưa có dữ liệu', 20, 40);
    return;
  }
  note.textContent = '';
  const max = Math.max(1, ...perMinute.map((p) => p.count));
  const padL = 40, padB = 24, padT = 12, padR = 12;
  const cw = W - padL - padR, ch = H - padT - padB;
  ctx.strokeStyle = '#dbe2ea';
  ctx.fillStyle = '#5a6b7d';
  ctx.font = '11px Segoe UI, Arial';
  for (let i = 0; i <= 4; i++) {
    const y = padT + ch - (ch * i / 4);
    ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
    ctx.fillText(String(Math.round(max * i / 4)), 8, y + 4);
  }
  const step = perMinute.length > 1 ? cw / (perMinute.length - 1) : 0;
  ctx.strokeStyle = '#16324f';
  ctx.lineWidth = 2;
  ctx.beginPath();
  perMinute.forEach((p, i) => {
    const x = padL + step * i;
    const y = padT + ch - (ch * p.count / max);
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  });
  ctx.stroke();
  ctx.fillStyle = '#16324f';
  perMinute.forEach((p, i) => {
    const x = padL + step * i;
    const y = padT + ch - (ch * p.count / max);
    ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.fill();
    if (i % Math.ceil(perMinute.length / 8) === 0) {
      ctx.fillStyle = '#5a6b7d';
      ctx.fillText(p.minute, x - 12, H - 6);
      ctx.fillStyle = '#16324f';
    }
  });
}

function renderQueues(snap) {
  const body = $('queues');
  const note = $('queueNotice');
  body.innerHTML = '';
  note.innerHTML = '';
  if (!snap.queues.available) {
    note.innerHTML = '<div class="notice">Không đọc được RabbitMQ Management API (' + escapeHtml(snap.queues.error || '') + '). Kiểm tra RabbitMQ đã chạy chưa.</div>';
    return;
  }
  if (snap.queues.items.length === 0) {
    note.innerHTML = '<div class="notice">Chưa có hàng đợi nào.</div>';
    return;
  }
  snap.queues.items.forEach((q) => {
    const tr = document.createElement('tr');
    if (q.isDlq && q.total > 0) tr.className = 'dlq-alert';
    const tdName = document.createElement('td');
    tdName.textContent = q.name;
    if (q.isDlq) {
      const b = document.createElement('span');
      b.className = 'badge-dlq';
      b.textContent = 'DLQ';
      tdName.appendChild(b);
    }
    tr.appendChild(tdName);
    [q.ready, q.unacked, q.total, q.consumers].forEach((v) => {
      const td = document.createElement('td');
      td.textContent = v;
      tr.appendChild(td);
    });
    const tdBtn = document.createElement('td');
    if (q.isDlq && q.total > 0) {
      const btn = document.createElement('button');
      btn.className = 'small';
      btn.textContent = 'Xem nội dung';
      btn.addEventListener('click', () => peekDlq(q.name));
      tdBtn.appendChild(btn);
    }
    tr.appendChild(tdBtn);
    body.appendChild(tr);
  });
}

function escapeHtml(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function renderAll(snap) {
  renderContainers(snap);
  renderServices(snap);
  renderStats(snap);
  renderQueues(snap);
}

async function peekDlq(queue) {
  const box = $('dlqDetail');
  box.style.display = 'block';
  box.textContent = 'Đang đọc ' + queue + '...';
  try {
    const res = await fetch('/api/scenarios/dlq-peek', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ queue, count: 5 }),
    });
    const data = await res.json();
    if (!data.ok) {
      box.textContent = 'Lỗi: ' + (data.error || 'không đọc được');
      return;
    }
    if (data.messages.length === 0) {
      box.textContent = 'Hàng đợi ' + queue + ' hiện không còn message nào.';
      return;
    }
    box.textContent = 'Nội dung ' + data.messages.length + ' message trong ' + queue + ':\n\n' +
      data.messages.map((m, i) => '--- Message ' + (i + 1) + ' ---\n' + m.payload).join('\n\n');
    addLog('Đã xem ' + data.messages.length + ' message trong ' + queue);
  } catch (err) {
    box.textContent = 'Lỗi: ' + err.message;
  }
}

async function runButton(btn, fn) {
  btn.disabled = true;
  try { await fn(); } finally { btn.disabled = false; }
}

$('btnOrder').addEventListener('click', () => runButton($('btnOrder'), async () => {
  const box = $('resOrder');
  box.textContent = 'Đang tạo đơn hàng...';
  try {
    const res = await fetch('/api/scenarios/create-order', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    const data = await res.json();
    if (!data.ok) {
      const msg = data.sent ? ('Gateway trả ' + data.sent.status + ': ' + JSON.stringify(data.sent.body)) : (data.error || 'Không rõ nguyên nhân');
      box.textContent = 'Tạo đơn thất bại. ' + msg;
      addLog('Kịch bản 1 thất bại: ' + msg);
      return;
    }
    const f = data.final;
    box.textContent = 'Đã tạo đơn ' + data.sent.orderId + ' (202, tổng ' + data.sent.totalAmount + 'đ).\nTrạng thái cuối: ' + (f ? f.status : 'không rõ sau 6 giây') +
      (f && f.crm ? '\nĐiểm đã cộng: ' + f.crm.points : '') +
      (f && f.tms ? '\nVận đơn: ' + f.tms.status : '');
    addLog('Kịch bản 1: đơn ' + data.sent.orderId + ' -> ' + (f ? f.status : 'không rõ'));
  } catch (err) {
    box.textContent = 'Lỗi: ' + err.message;
  }
}));

$('btnSpam').addEventListener('click', () => runButton($('btnSpam'), async () => {
  const box = $('resSpam');
  const bar = $('spamBar');
  box.textContent = 'Đang gửi 50 request...';
  bar.style.display = 'none';
  try {
    const res = await fetch('/api/scenarios/spam-stock', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ count: 50 }) });
    const data = await res.json();
    box.textContent = 'Đã gửi ' + data.sent + ' request trong ' + data.durationMs + ' ms.\n200 OK: ' + data.ok200 + '\n429 Too Many Requests: ' + data.tooMany429 + '\nKhác: ' + data.other;
    bar.style.display = 'flex';
    bar.children[0].style.width = (data.ok200 / data.sent * 100) + '%';
    bar.children[1].style.width = (data.tooMany429 / data.sent * 100) + '%';
    addLog('Kịch bản 2: 200 x ' + data.ok200 + ', 429 x ' + data.tooMany429);
  } catch (err) {
    box.textContent = 'Lỗi: ' + err.message;
  }
}));

$('btnTmsDown').addEventListener('click', () => runButton($('btnTmsDown'), async () => {
  const box = $('resTms');
  box.textContent = 'Đang dừng container TMS...';
  try {
    const res = await fetch('/api/scenarios/tms-down', { method: 'POST' });
    const data = await res.json();
    box.textContent = data.ok
      ? 'Đã dừng container cs02-tms. Giờ bấm “Chạy: Tạo đơn hàng” ở kịch bản 1, rồi xem hàng đợi tms.order-created tăng lên ở bảng trên.'
      : 'Lỗi: ' + (data.error || 'không dừng được');
    addLog(data.ok ? 'Kịch bản 3: đã dừng TMS' : 'Kịch bản 3 lỗi: ' + data.error);
  } catch (err) {
    box.textContent = 'Lỗi: ' + err.message;
  }
}));

$('btnTmsUp').addEventListener('click', () => runButton($('btnTmsUp'), async () => {
  const box = $('resTms');
  box.textContent = 'Đang bật lại container TMS...';
  try {
    const res = await fetch('/api/scenarios/tms-up', { method: 'POST' });
    const data = await res.json();
    box.textContent = data.ok
      ? 'Đã bật lại container cs02-tms.' + (data.gatewayReloaded ? ' Đã nạp lại cấu hình Nginx.' : ' Không nạp lại được Nginx, nếu tra cứu vận đơn báo 502 thì chạy: docker restart cs02-gateway') + ' Hàng đợi tms.order-created sẽ giảm dần về 0.'
      : 'Lỗi: ' + (data.error || 'không bật được');
    addLog(data.ok ? 'Kịch bản 3: đã bật lại TMS' : 'Kịch bản 3 lỗi: ' + data.error);
  } catch (err) {
    box.textContent = 'Lỗi: ' + err.message;
  }
}));

$('btnAi').addEventListener('click', () => runButton($('btnAi'), async () => {
  const box = $('resAi');
  box.textContent = 'Đang chuyển đổi...';
  try {
    const res = await fetch('/api/scenarios/ai-convert', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ input: $('aiInput').value }),
    });
    const data = await res.json();
    if (!data.ok) {
      box.textContent = data.note || ('Lỗi: ' + (data.error || 'không chuyển đổi được'));
      addLog('Kịch bản 4: ' + (data.error || 'chưa sẵn sàng'));
      return;
    }
    box.textContent = 'Kết quả:\n' + JSON.stringify(data.result, null, 2);
    addLog('Kịch bản 4: đã chuyển đổi xong');
  } catch (err) {
    box.textContent = 'Lỗi: ' + err.message;
  }
}));

// Cập nhật đồng hồ.
setInterval(() => { $('clock').textContent = timeNow(); }, 1000);
$('clock').textContent = timeNow();

// Nhận số liệu trực tiếp qua SSE, hỏng thì tự chuyển sang gọi API mỗi 5 giây.
let fallbackTimer = null;
function startFallback() {
  if (fallbackTimer) return;
  fallbackTimer = setInterval(async () => {
    try {
      const res = await fetch('/api/health');
      renderAll(await res.json());
      setConn(true);
    } catch { setConn(false); }
  }, 5000);
}

const events = new EventSource('/api/events');
events.onmessage = (e) => {
  try {
    renderAll(JSON.parse(e.data));
    setConn(true);
    if (fallbackTimer) { clearInterval(fallbackTimer); fallbackTimer = null; }
  } catch { /* bỏ qua khung hình lỗi */ }
};
events.onerror = () => {
  setConn(false);
  startFallback();
};
addLog('Dashboard đã mở. Đang chờ số liệu từ hệ thống.');
</script>
</body>
</html>
```
