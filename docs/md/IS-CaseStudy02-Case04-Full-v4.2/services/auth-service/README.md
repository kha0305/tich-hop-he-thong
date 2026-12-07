<!-- Nguồn trong zip: services/auth-service/README.md -->

# Auth Service (cổng 3006, nội bộ, không mở ra host)

Cấp và kiểm tra JWT cho hệ thống (Case Study 03, mục 3.2).

## Endpoint

- `GET /health` — kiểm tra sống, không cần token.
- `POST /auth/login` — body `{"username", "password"}`, trả về
  `{"token", "tokenType": "Bearer", "expiresIn": 3600, "user"}`.
  Sai tài khoản hoặc mật khẩu trả về 401 `INVALID_CREDENTIALS`.
- `GET /auth/verify` — gateway gọi qua nginx `auth_request`, đọc token
  từ header `Authorization: Bearer <token>`. Token hợp lệ trả 200
  `{"valid": true, "user"}`, thiếu/sai/hết hạn trả 401.

## Biến môi trường

- `JWT_SECRET` — secret ký token (HS256), phải giống ở mọi service.
- `AUTH_ADMIN_USER` / `AUTH_ADMIN_PASSWORD` — tài khoản demo duy nhất
  (mặc định `admin` / `admin123`).
- `PORT` — mặc định 3006.

## Lấy token thử bằng curl

```bash
curl -s -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

Rồi gọi API kèm token:

```bash
curl -s http://localhost:8080/api/wms/inventory/SKU-001 \
  -H "Authorization: Bearer <token>"
```

Token hết hạn sau 1 giờ; đăng nhập lại để lấy token mới.
Tài khoản demo chỉ dùng cho lớp học, không dùng mật khẩu này ở hệ thống thật.
