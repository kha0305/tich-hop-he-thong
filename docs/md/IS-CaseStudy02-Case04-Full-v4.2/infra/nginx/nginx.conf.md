<!-- Nguồn trong zip: infra/nginx/nginx.conf -->

```nginx
# Nginx lam API Gateway: mot diem truy cap, dinh tuyen request den cac API.
# Bao mat (Case Study 03, muc 3.2): moi request /api/* phai co JWT hop le
# trong header Authorization: Bearer <token>, tru /api/auth/login va cac
# /health. Gateway kiem tra qua auth_request toi auth-service.
events { worker_connections 1024; }

http {
    # Rate Limiting: 100 request/phut theo IP, vuot thi tra 429
    limit_req_zone $binary_remote_addr zone=api:10m rate=100r/m;

    # DNS cua Docker (127.0.0.11): nginx phan giai lai ten service theo
    # tung request thay vi nho dia chi cu tu luc khoi dong. Khong co dong
    # nay, sau khi build lai container (doi dia chi IP) thi gateway van
    # goi vao dia chi cu va tra 502, phai restart gateway bang tay.
    # proxy_pass phai dung bien ($ten) thi nginx moi phan giai lai o
    # thoi diem chay; dung khoi upstream co dinh thi nginx chi phan giai
    # mot lan luc khoi dong. Chu y: proxy_pass dung bien thi chi gui
    # dung phan URI ghi trong lenh, khong tu noi phan con lai cua duong
    # dan, nen moi location phai dung rewrite de cat tien to truoc.
    # Cache DNS chi giu toi da 10 giay.
    resolver 127.0.0.11 valid=10s ipv6=off;
    resolver_timeout 5s;

    server {
        listen 80;

        # Kiem tra token: goi auth-service, tra 200 moi cho qua, 401 thi chan.
        location = /_auth {
            internal;
            set $auth_upstream auth-service:3006;
            proxy_pass http://$auth_upstream/auth/verify;
            proxy_pass_request_body off;
            proxy_set_header Content-Length "";
            proxy_set_header Authorization $http_authorization;
        }

        # Dang nhap lay token: cong khai, khong can token.
        # rewrite cat tien to /api/auth/ roi gan lai /auth/ truoc khi
        # chuyen tiep: /api/auth/login -> /auth/login (dung route POST
        # /auth/login cua auth-service).
        location /api/auth/ {
            limit_req zone=api burst=10 nodelay;
            limit_req_status 429;
            set $auth_upstream auth-service:3006;
            rewrite ^/api/auth/(.*)$ /auth/$1 break;
            proxy_pass http://$auth_upstream;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }

        # Health check: cong khai de giam sat va Docker healthcheck.
        # Van chiu rate limit nhu cac API khac (test rate limit dung duong dan nay).
        location = /api/wms/health {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
            set $wms_upstream wms-system:3001;
            proxy_pass http://$wms_upstream/health;
            proxy_set_header Host $host;
        }
        location = /api/crm/health {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
            set $crm_upstream crm-system:3002;
            proxy_pass http://$crm_upstream/health;
            proxy_set_header Host $host;
        }
        location = /api/tms/health {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
            set $tms_upstream tms-system:3003;
            proxy_pass http://$tms_upstream/health;
            proxy_set_header Host $host;
        }
        location = /api/orders/health {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
            set $order_upstream order-process:3004;
            proxy_pass http://$order_upstream/health;
            proxy_set_header Host $host;
        }

        # rewrite cat bo tien to location truoc khi chuyen tiep.
        # Vi du: /api/wms/health -> /health ; /api/orders/ -> /
        location /api/orders/ {
            # Burst lon hon cho phep dot tao don dong thoi (TC08: 25 request)
            limit_req zone=api burst=40 nodelay;
            limit_req_status 429;
            auth_request /_auth;
            set $order_upstream order-process:3004;
            rewrite ^/api/orders/(.*)$ /$1 break;
            proxy_pass http://$order_upstream;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }
        location = /api/orders {
            limit_req zone=api burst=40 nodelay;
            limit_req_status 429;
            auth_request /_auth;
            set $order_upstream order-process:3004;
            proxy_pass http://$order_upstream/;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }
        location /api/test/ {
            # Endpoint test (TC08...): 1 request duy nhat, khong lo rate limit
            limit_req zone=api burst=40 nodelay;
            limit_req_status 429;
            auth_request /_auth;
            set $order_upstream order-process:3004;
            rewrite ^/api/test/(.*)$ /$1 break;
            proxy_pass http://$order_upstream;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }
        location /api/wms/ {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
            auth_request /_auth;
            set $wms_upstream wms-system:3001;
            rewrite ^/api/wms/(.*)$ /$1 break;
            proxy_pass http://$wms_upstream;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }
        location /api/crm/ {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
            auth_request /_auth;
            set $crm_upstream crm-system:3002;
            rewrite ^/api/crm/(.*)$ /$1 break;
            proxy_pass http://$crm_upstream;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }
        location /api/tms/ {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
            auth_request /_auth;
            set $tms_upstream tms-system:3003;
            rewrite ^/api/tms/(.*)$ /$1 break;
            proxy_pass http://$tms_upstream;
            proxy_set_header Host $host;
            proxy_set_header X-Request-ID $request_id;
        }
    }
}
```
