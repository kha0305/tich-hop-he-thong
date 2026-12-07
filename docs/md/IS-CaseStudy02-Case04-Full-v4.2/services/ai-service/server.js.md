<!-- Nguồn trong zip: services/ai-service/server.js -->

```javascript
// AI Data Mapping (Case Study 04): chuyển dữ liệu POS cũ (JSON/XML dị biệt)
// sang mô hình chuẩn (Canonical Data Model) của REST API mới.
// Ví dụ: {"MA_SP": "SKU123", "SOLUONG": 5, "GIABAN": 150000}
//     -> {"sku": "SKU123", "quantity": 5, "unitPrice": 150000}
// Cách chạy: nếu cấu hình LLM (Ollama local hoặc API tương thích OpenAI)
// thì gọi LLM chuyển đổi rồi kiểm tra lại bằng schema; nếu không có LLM
// hoặc LLM trả kết quả sai thì dùng bảng ánh xạ có sẵn (rule engine).
// Mọi kết quả, dù từ LLM hay từ bảng, đều phải qua bước kiểm tra schema.
const express = require('express');

const PORT = process.env.PORT || 3005;
const OLLAMA_URL = (process.env.OLLAMA_URL || '').replace(/\/$/, '');
const OLLAMA_MODEL = process.env.OLLAMA_MODEL || 'llama3.2';
const LLM_API_URL = (process.env.LLM_API_URL || '').replace(/\/$/, '');
const LLM_API_KEY = process.env.LLM_API_KEY || '';
const LLM_MODEL = process.env.LLM_MODEL || 'gpt-4o-mini';
const LLM_TIMEOUT_MS = 120000;

// Mô hình chuẩn của hệ thống mới.
const CANONICAL = {
  sku: 'Mã sản phẩm (bắt buộc, chuỗi không rỗng)',
  quantity: 'Số lượng (bắt buộc, số nguyên dương)',
  unitPrice: 'Đơn giá (bắt buộc, số >= 0, đơn vị VNĐ)',
  productName: 'Tên sản phẩm (tùy chọn)',
  customerId: 'Mã khách hàng (tùy chọn)',
};

// Bảng ánh xạ: khóa đã chuẩn hóa (viết hoa, bỏ dấu, bỏ _ và khoảng trắng)
// -> trường chuẩn. Ví dụ "MA_SP", "MA SAN PHAM", "maSp" đều thành "MASP".
const FIELD_MAP = {
  MASP: 'sku', MASANPHAM: 'sku', MAHANG: 'sku', SKU: 'sku',
  PRODUCTCODE: 'sku', MA: 'sku',
  SOLUONG: 'quantity', SL: 'quantity', QTY: 'quantity', QUANTITY: 'quantity',
  GIABAN: 'unitPrice', GIA: 'unitPrice', DONGIA: 'unitPrice',
  PRICE: 'unitPrice', UNITPRICE: 'unitPrice',
  TENSP: 'productName', TENSANPHAM: 'productName', TEN: 'productName',
  NAME: 'productName', PRODUCTNAME: 'productName',
  MAKH: 'customerId', MAKHACHHANG: 'customerId', CUSTOMERID: 'customerId',
  CUSTOMER: 'customerId',
};

function log(level, message) {
  const ts = new Date().toISOString();
  console.log(`[${ts}] [ai-service] [${level}] [-] ${message}`);
}

async function fetchJson(url, options = {}, timeoutMs = 10000) {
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

function normalizeKey(key) {
  return String(key)
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '') // bỏ dấu tiếng Việt
    .toUpperCase()
    .replace(/[\s_.-]/g, '');
}

// Chuyển giá trị thành số, hiểu dấu phân cách hàng nghìn kiểu Việt Nam.
// "150.000" -> 150000, "150,000" -> 150000, "15.5" -> 15.5, 150000 -> 150000.
function normalizeNumber(value) {
  if (typeof value === 'number') return Number.isFinite(value) ? value : NaN;
  if (typeof value !== 'string') return NaN;
  let s = value.trim().replace(/\s/g, '');
  if (s === '') return NaN;
  s = s.replace(/,/g, ''); // dấu phẩy luôn là phân cách hàng nghìn
  if (/^-?\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, ''); // "150.000"
  const n = Number(s);
  return Number.isFinite(n) ? n : NaN;
}

// Đọc XML phẳng (chỉ 1 cấp thẻ con), ví dụ:
// <SANPHAM><MA_SP>SKU123</MA_SP><SOLUONG>5</SOLUONG></SANPHAM>
function parseFlatXml(xml) {
  const data = {};
  const re = /<([A-Za-z_][\w.-]*)>([^<>]*)<\/\1>/g;
  let m;
  while ((m = re.exec(xml)) !== null) {
    data[m[1]] = m[2].trim();
  }
  if (Object.keys(data).length === 0) {
    throw new Error('XML không có thẻ con hoặc không phải XML phẳng 1 cấp');
  }
  return data;
}

// Nhận đầu vào: object JSON, chuỗi JSON, hoặc chuỗi XML phẳng.
function parseInput(input) {
  if (input !== null && typeof input === 'object' && !Array.isArray(input)) {
    return { format: 'json', data: input };
  }
  if (typeof input !== 'string' || input.trim() === '') {
    throw new Error('Đầu vào rỗng hoặc không đúng kiểu (cần object JSON, chuỗi JSON hoặc chuỗi XML)');
  }
  const text = input.trim();
  if (text.startsWith('{')) {
    try {
      const data = JSON.parse(text);
      if (data === null || typeof data !== 'object' || Array.isArray(data)) {
        throw new Error('JSON phải là 1 object, không nhận mảng');
      }
      return { format: 'json', data };
    } catch (err) {
      throw new Error(`JSON không hợp lệ: ${err.message}`);
    }
  }
  if (text.startsWith('<')) {
    return { format: 'xml', data: parseFlatXml(text) };
  }
  throw new Error('Không nhận dạng được định dạng (cần JSON hoặc XML)');
}

// Ánh xạ object phẳng sang mô hình chuẩn bằng bảng FIELD_MAP.
function mapWithRules(data) {
  const output = {};
  const warnings = [];
  for (const [key, value] of Object.entries(data)) {
    const field = FIELD_MAP[normalizeKey(key)];
    if (!field) {
      warnings.push(`Trường "${key}" không có trong bảng ánh xạ, đã bỏ qua`);
      continue;
    }
    if (output[field] !== undefined) {
      warnings.push(`Trường "${key}" trùng với trường đã ánh xạ sang "${field}", đã giữ giá trị đầu tiên`);
      continue;
    }
    if (field === 'quantity' || field === 'unitPrice') {
      const n = normalizeNumber(value);
      if (Number.isNaN(n)) {
        warnings.push(`Trường "${key}" có giá trị không phải số: ${JSON.stringify(value)}`);
        continue;
      }
      output[field] = n;
    } else {
      output[field] = typeof value === 'string' ? value.trim() : value;
    }
  }
  return { output, warnings };
}

// Kiểm tra kết quả theo mô hình chuẩn. Đây là bước sinh viên xác minh
// đầu ra của AI (theo yêu cầu ở tài liệu hướng dẫn, mục 6).
function validateOutput(output) {
  const errors = [];
  if (typeof output.sku !== 'string' || output.sku === '') {
    errors.push('Thiếu trường bắt buộc "sku" (mã sản phẩm)');
  }
  if (output.quantity === undefined) {
    errors.push('Thiếu trường bắt buộc "quantity" (số lượng)');
  } else if (!Number.isInteger(output.quantity) || output.quantity <= 0) {
    errors.push(`"quantity" phải là số nguyên dương, nhận được ${JSON.stringify(output.quantity)}`);
  }
  if (output.unitPrice === undefined) {
    errors.push('Thiếu trường bắt buộc "unitPrice" (đơn giá)');
  } else if (typeof output.unitPrice !== 'number' || output.unitPrice < 0) {
    errors.push(`"unitPrice" phải là số >= 0, nhận được ${JSON.stringify(output.unitPrice)}`);
  }
  for (const f of ['productName', 'customerId']) {
    if (output[f] !== undefined && (typeof output[f] !== 'string' || output[f] === '')) {
      delete output[f];
    }
  }
  return errors;
}

function llmMode() {
  if (OLLAMA_URL) return 'ollama';
  if (LLM_API_KEY) return 'openai';
  return null;
}

function mappingPrompt(inputText) {
  return [
    {
      role: 'system',
      content: 'Bạn chuyển dữ liệu bán hàng cũ sang mô hình chuẩn JSON. ' +
        'Chỉ trả về đúng 1 object JSON, không thêm chữ giải thích. ' +
        'Các trường chuẩn: sku (string, mã sản phẩm), quantity (số nguyên dương), ' +
        'unitPrice (số >= 0, đơn giá VNĐ), productName (string, tùy chọn), ' +
        'customerId (string, tùy chọn). Tên trường cũ thường là tiếng Việt không dấu, ' +
        'ví dụ MA_SP là sku, SOLUONG là quantity, GIABAN là unitPrice.',
    },
    { role: 'user', content: `Chuyển dữ liệu sau sang mô hình chuẩn:\n${inputText}` },
  ];
}

function extractJson(text) {
  const start = text.indexOf('{');
  const end = text.lastIndexOf('}');
  if (start === -1 || end === -1 || end <= start) {
    throw new Error('LLM không trả về JSON');
  }
  return JSON.parse(text.slice(start, end + 1));
}

async function callLlm(inputText) {
  const mode = llmMode();
  const messages = mappingPrompt(inputText);
  if (mode === 'ollama') {
    const r = await fetchJson(`${OLLAMA_URL}/api/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: OLLAMA_MODEL, messages, stream: false, format: 'json' }),
    }, LLM_TIMEOUT_MS);
    if (r.status !== 200) throw new Error(`Ollama trả ${r.status}`);
    const content = r.body?.message?.content || '';
    return extractJson(content);
  }
  const base = LLM_API_URL || 'https://api.openai.com/v1';
  const r = await fetchJson(`${base}/chat/completions`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${LLM_API_KEY}`,
    },
    body: JSON.stringify({
      model: LLM_MODEL, messages, temperature: 0,
      response_format: { type: 'json_object' },
    }),
  }, LLM_TIMEOUT_MS);
  if (r.status !== 200) throw new Error(`LLM API trả ${r.status}`);
  const content = r.body?.choices?.[0]?.message?.content || '';
  return extractJson(content);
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
app.use(express.json({ limit: '256kb' }));
app.use(requireAuth);

app.get('/health', (req, res) => {
  const mode = llmMode();
  res.json({
    service: 'ai-service',
    status: 'ok',
    engine: mode ? 'llm' : 'rule',
    llmMode: mode,
    llmModel: mode === 'ollama' ? OLLAMA_MODEL : (mode === 'openai' ? LLM_MODEL : null),
  });
});

// Bảng ánh xạ công khai để giảng viên đối chiếu khi chấm.
app.get('/mapping', (req, res) => {
  res.json({
    canonical: CANONICAL,
    fields: {
      sku: ['MA_SP', 'MA_SAN_PHAM', 'MA_HANG', 'SKU', 'PRODUCT_CODE', 'MA'],
      quantity: ['SOLUONG', 'SO_LUONG', 'SL', 'QTY', 'QUANTITY'],
      unitPrice: ['GIABAN', 'GIA_BAN', 'GIA', 'DON_GIA', 'PRICE', 'UNIT_PRICE'],
      productName: ['TEN_SP', 'TEN_SAN_PHAM', 'TEN', 'NAME', 'PRODUCT_NAME'],
      customerId: ['MA_KH', 'MA_KHACH_HANG', 'CUSTOMER_ID', 'CUSTOMER'],
    },
    notes: [
      'Tên trường không phân biệt hoa thường, dấu tiếng Việt, dấu _ và khoảng trắng.',
      'Số lượng và đơn giá hiểu dấu phân cách hàng nghìn ("150.000" thành 150000).',
      'XML chỉ hỗ trợ dạng phẳng 1 cấp thẻ con.',
    ],
  });
});

app.post('/convert', async (req, res) => {
  const started = Date.now();
  const input = req.body?.input;
  let parsed;
  try {
    parsed = parseInput(input);
  } catch (err) {
    return res.status(400).json({ ok: false, error: err.message });
  }

  const warnings = [];
  let engine = 'rule';
  let llmAttempted = false;
  let llmError = null;

  // Thử LLM trước nếu đã cấu hình; kết quả vẫn phải qua bảng ánh xạ
  // và kiểm tra schema như mọi đầu ra khác.
  if (llmMode()) {
    llmAttempted = true;
    try {
      const llmRaw = await callLlm(typeof input === 'string' ? input : JSON.stringify(input));
      const mapped = mapWithRules(llmRaw);
      const errors = validateOutput(mapped.output);
      if (errors.length > 0) throw new Error(`LLM trả kết quả sai schema: ${errors.join('; ')}`);
      warnings.push(...mapped.warnings);
      log('info', `Đã chuyển đổi bằng LLM (${llmMode()}) trong ${Date.now() - started} ms`);
      return res.json({
        ok: true, engine: 'llm', llmMode: llmMode(), input: parsed.data,
        output: mapped.output, warnings, processingMs: Date.now() - started,
      });
    } catch (err) {
      llmError = err.message;
      warnings.push(`LLM lỗi (${err.message}) nên đã dùng bảng ánh xạ`);
      log('warn', `LLM lỗi, dùng bảng ánh xạ: ${err.message}`);
    }
  }

  const mapped = mapWithRules(parsed.data);
  warnings.push(...mapped.warnings);
  const errors = validateOutput(mapped.output);
  if (errors.length > 0) {
    return res.status(422).json({
      ok: false, engine, llmAttempted, llmError,
      error: 'Dữ liệu sau khi chuyển đổi không đúng mô hình chuẩn',
      details: errors, partialOutput: mapped.output, warnings,
      processingMs: Date.now() - started,
    });
  }
  log('info', `Đã chuyển đổi bằng bảng ánh xạ trong ${Date.now() - started} ms`);
  res.json({
    ok: true, engine, llmAttempted, llmError, input: parsed.data,
    output: mapped.output, warnings, processingMs: Date.now() - started,
  });
});

app.listen(PORT, '0.0.0.0', () => {
  const mode = llmMode();
  log('info', `AI Service lắng nghe ở cổng ${PORT} (chế độ: ${mode ? `LLM ${mode}` : 'bảng ánh xạ'})`);
});
```
