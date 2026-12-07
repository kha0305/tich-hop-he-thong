<!-- Nguồn trong zip: infra/nginx/nginx.host.conf -->

```nginx
# Nginx lam API Gateway: mot diem truy cap, dinh tuyen request den cac API.
events { worker_connections 1024; }

http {
    # Rate Limiting: 100 request/phut theo IP, vuot thi tra 429
    limit_req_zone $binary_remote_addr zone=api:10m rate=100r/m;

    upstream order_api { server host.docker.internal:3004; }
    upstream wms_api   { server host.docker.internal:3001; }
    upstream crm_api   { server host.docker.internal:3002; }
    upstream tms_api   { server host.docker.internal:3003; }

    server {
        listen 80;

        # proxy_pass co dau / cuoi se cat bo tien to location truoc khi chuyen tiep.
        # Vi du: /api/wms/health -> /health ; /api/orders/ -> /
        location /api/orders/ {
            # Burst lon hon cho phep dot tao don dong thoi (TC08: 25 request)
            limit_req zone=api burst=40 nodelay;
            limit_req_status 429;
            proxy_pass http://order_api/;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }
        location /api/wms/ {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
            proxy_pass http://wms_api/;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }
        location /api/crm/ {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
            proxy_pass http://crm_api/;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }
        location /api/tms/ {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
            proxy_pass http://tms_api/;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }
    }
}
```
