<!-- Nguồn trong zip: services/auth-service/server.js -->

```javascript
// Auth Service: cap JWT cho he thong (Case Study 03, muc 3.2).
// - POST /auth/login: doi username/password lay JWT (HS256, han 1 gio).
// - GET /auth/verify: gateway goi qua nginx auth_request de kiem tra token.
// - GET /health: kiem tra song.
// Chi co 1 tai khoan demo (AUTH_ADMIN_USER/AUTH_ADMIN_PASSWORD trong .env).
// Day la ban demo cho lop hoc; he thong that phai luu mat khau da hash
// trong database thay vi de dang text trong bien moi truong.
const express = require('express');
const jwt = require('jsonwebtoken');

const PORT = process.env.PORT || 3006;
const JWT_SECRET = process.env.JWT_SECRET || 'dev-secret-change-me';
const JWT_EXPIRES_IN = 3600; // giay (1 gio)
const ADMIN_USER = process.env.AUTH_ADMIN_USER || 'admin';
const ADMIN_PASSWORD = process.env.AUTH_ADMIN_PASSWORD || 'admin123';

function log(level, correlationId, message) {
  const ts = new Date().toISOString();
  console.log(`[${ts}] [auth-service] [${level}] [${correlationId || '-'}] ${message}`);
}

const app = express();
app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ service: 'auth-service', status: 'ok' });
});

app.post('/auth/login', (req, res) => {
  const { username, password } = req.body || {};
  if (!username || !password) {
    return res.status(400).json({ error: 'INVALID_REQUEST', note: 'Thieu username hoac password' });
  }
  if (username !== ADMIN_USER || password !== ADMIN_PASSWORD) {
    log('warn', '-', `Dang nhap sai cho tai khoan ${username}`);
    return res.status(401).json({ error: 'INVALID_CREDENTIALS' });
  }
  const token = jwt.sign({ sub: username, role: 'admin' }, JWT_SECRET, { expiresIn: JWT_EXPIRES_IN });
  log('info', '-', `Da cap token cho ${username}`);
  res.json({ token, tokenType: 'Bearer', expiresIn: JWT_EXPIRES_IN, user: { username, role: 'admin' } });
});

app.get('/auth/verify', (req, res) => {
  const h = req.headers.authorization || '';
  const token = h.startsWith('Bearer ') ? h.slice(7) : '';
  if (!token) return res.status(401).json({ error: 'MISSING_TOKEN' });
  try {
    const payload = jwt.verify(token, JWT_SECRET);
    res.json({ valid: true, user: { username: payload.sub, role: payload.role } });
  } catch (err) {
    return res.status(401).json({ error: err.name === 'TokenExpiredError' ? 'TOKEN_EXPIRED' : 'INVALID_TOKEN' });
  }
});

app.listen(PORT, () => {
  log('info', '-', `Auth Service lang nghe cong ${PORT}`);
});
```
