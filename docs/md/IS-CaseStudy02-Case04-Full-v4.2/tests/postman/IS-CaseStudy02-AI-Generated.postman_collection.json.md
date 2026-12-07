<!-- Nguồn trong zip: tests/postman/IS-CaseStudy02-AI-Generated.postman_collection.json -->

```json
{
  "info": {
    "name": "IS-CaseStudy02 AI Generated",
    "description": "Nhom 1 sinh theo quy tac vi LLM khong tra loi duoc; cac nhom con lai do LLM sinh. Chay lai script khi Ollama san sang de lay ban day du do LLM sinh.",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "variable": [
    {
      "key": "baseUrl",
      "value": "http://localhost:8080"
    },
    {
      "key": "token",
      "value": ""
    }
  ],
  "item": [
    {
      "name": "00 - Login lay token (JWT)",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "url": "{{baseUrl}}/api/auth/login",
        "body": {
          "mode": "raw",
          "raw": "{\"username\": \"admin\", \"password\": \"admin123\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "var json = pm.response.json();",
              "if (json.token) { pm.collectionVariables.set(\"token\", json.token); }",
              "pm.test(\"Login tra token\", function () { pm.expect(json.token).to.exist; });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "POST /api/auth/login",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "url": "{{baseUrl}}/api/auth/login",
        "body": {
          "mode": "raw",
          "raw": "{\"password\": \"admin123\", \"username\": \"admin\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(\"Status la 200\", function () { pm.response.to.have.status(200); });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "GET /api/auth/verify",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/auth/verify"
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(\"Status la 200\", function () { pm.response.to.have.status(200); });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "GET /api/auth/verify (khong token -> 401)",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "url": "{{baseUrl}}/api/auth/verify"
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(\"Status la 401\", function () { pm.response.to.have.status(401); });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "GET /api/crm/customers/{id}",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/crm/customers/CUS-001"
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(\"Status la 200\", function () { pm.response.to.have.status(200); });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "GET /api/crm/customers/{id} (khong token -> 401)",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "url": "{{baseUrl}}/api/crm/customers/CUS-001"
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(\"Status la 401\", function () { pm.response.to.have.status(401); });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "GET /api/crm/health",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "url": "{{baseUrl}}/api/crm/health"
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(\"Status la 200\", function () { pm.response.to.have.status(200); });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "GET /api/crm/loyalty/orders/{orderId}",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/crm/loyalty/orders/ORD-TEST-001"
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(\"Status la 200\", function () { pm.response.to.have.status(200); });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "GET /api/crm/loyalty/orders/{orderId} (khong token -> 401)",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "url": "{{baseUrl}}/api/crm/loyalty/orders/ORD-TEST-001"
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(\"Status la 401\", function () { pm.response.to.have.status(401); });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "POST /api/crm/loyalty/points",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/crm/loyalty/points",
        "body": {
          "mode": "raw",
          "raw": "{\"customerId\": \"CUS-001\", \"orderId\": \"ORD-TEST-001\", \"points\": 150}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(\"Status la 200\", function () { pm.response.to.have.status(200); });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "POST /api/crm/loyalty/points (khong token -> 401)",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "url": "{{baseUrl}}/api/crm/loyalty/points",
        "body": {
          "mode": "raw",
          "raw": "{\"customerId\": \"CUS-001\", \"orderId\": \"ORD-TEST-001\", \"points\": 150}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(\"Status la 401\", function () { pm.response.to.have.status(401); });"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "pause-consumer",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/crm/test/pause-consumer",
        "body": {
          "mode": "json"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 200)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "pause-consumer-401",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer "
        },
        "url": "{{baseUrl}}/api/crm/test/pause-consumer",
        "body": {
          "mode": "json"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 401)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "replay-last-event",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/crm/test/replay-last-event",
        "body": {
          "mode": "json"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 200)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "replay-last-event-404",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/crm/test/replay-last-event",
        "body": {
          "mode": "json"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 404)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "resume-consumer",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/crm/test/resume-consumer",
        "body": {
          "mode": "json"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 200)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "resume-consumer-401",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer "
        },
        "url": "{{baseUrl}}/api/crm/test/resume-consumer",
        "body": {
          "mode": "json"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 401)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "orders",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/orders/",
        "body": {
          "mode": "json",
          "json": "{\"customerId\":\"CUS-001\",\"items\":[{\"quantity\":2,\"sku\":\"SKU-001\"}],$shippingAddress\":\"123 Duong ABC, Da Nang\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 202)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "orders-400",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/orders/",
        "body": {
          "mode": "json",
          "json": "{\"customerId\":\"CUS-001\",\"items\":[{\"quantity\":2,\"sku\":\"SKU-001\"}],$shippingAddress\":\"123 Duong ABC, Da Nang\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 400)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "orders-401",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer "
        },
        "url": "{{baseUrl}}/api/orders/",
        "body": {
          "mode": "json",
          "json": "{\"customerId\":\"CUS-001\",\"items\":[{\"quantity\":2,\"sku\":\"SKU-001\"}],$shippingAddress\":\"123 Duong ABC, Da Nang\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 401)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "orders-404",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/orders/",
        "body": {
          "mode": "json",
          "json": "{\"customerId\":\"CUS-001\",\"items\":[{\"quantity\":2,\"sku\":\"SKU-001\"}],$shippingAddress\":\"123 Duong ABC, Da Nang\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 404)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "orders-409",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/orders/",
        "body": {
          "mode": "json",
          "json": "{\"customerId\":\"CUS-001\",\"items\":[{\"quantity\":2,\"sku\":\"SKU-001\"}],$shippingAddress\":\"123 Duong ABC, Da Nang\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 409)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "orders-429",
      "request": {
        "method": "POST",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/orders/",
        "body": {
          "mode": "json",
          "json": "{\"customerId\":\"CUS-001\",\"items\":[{\"quantity\":2,\"sku\":\"SKU-001\"}],$shippingAddress\":\"123 Duong ABC, Da Nang\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 429)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "orders-health",
      "request": {
        "method": "GET",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/orders/health",
        "body": {
          "mode": "json"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 200)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "orders-stats",
      "request": {
        "method": "GET",
        "header": {
          "Authorization": "Bearer token"
        },
        "url": "{{baseUrl}}/api/orders/stats",
        "body": {
          "mode": "json"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(request.status === 200)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Lấy thông tin đơn hàng",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/orders/ORD-1795772886415-9619",
        "body": {}
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 200)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Lấy thông tin đơn hàng không có token",
      "request": {
        "method": "GET",
        "header": [],
        "url": "{{baseUrl}}/api/orders/ORD-1795772886415-9619",
        "body": {}
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 401)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Lấy thông tin đơn hàng không tồn tại",
      "request": {
        "method": "GET",
        "header": [],
        "url": "{{baseUrl}}/api/orders/ORD-TEST-001",
        "body": {}
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 404)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Thêm đơn hàng",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/test/burst-orders",
        "body": {
          "count": 25,
          "customerId": "CUS-001",
          "quantity": 1,
          "sku": "SKU-001"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 200)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Thêm đơn hàng không có token",
      "request": {
        "method": "POST",
        "header": [],
        "url": "{{baseUrl}}/api/test/burst-orders",
        "body": {
          "count": 25,
          "customerId": "CUS-001",
          "quantity": 1,
          "sku": "SKU-001"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 401)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Thêm đơn hàng không hợp lệ",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/test/burst-orders",
        "body": {
          "count": 25,
          "customerId": "CUS-001",
          "quantity": 1,
          "sku": ""
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 400)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Thêm đơn hàng không tồn tại",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/test/burst-orders",
        "body": {
          "count": 25,
          "customerId": "CUS-001",
          "quantity": 1,
          "sku": "SKU-001"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 404)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Kiểm tra sức khỏe",
      "request": {
        "method": "GET",
        "header": [],
        "url": "{{baseUrl}}/api/tms/health",
        "body": {}
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 200)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Lấy thông tin đơn hàng",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/tms/shipments/ORD-TEST-001",
        "body": {}
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 200)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Lấy thông tin đơn hàng không có token",
      "request": {
        "method": "GET",
        "header": [],
        "url": "{{baseUrl}}/api/tms/shipments/ORD-TEST-001",
        "body": {}
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 401)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Lấy thông tin đơn hàng không tồn tại",
      "request": {
        "method": "GET",
        "header": [],
        "url": "{{baseUrl}}/api/tms/shipments/ORD-TEST-001",
        "body": {}
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 404)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "Kiểm tra sức khỏe",
      "request": {
        "method": "GET",
        "header": [],
        "url": "{{baseUrl}}/api/wms/health",
        "body": {}
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(response.status === 200)"
            ]
          },
          "type": "text/javascript"
        }
      ]
    },
    {
      "name": "thanh_sao_release",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/release",
        "body": {
          "mode": "json",
          "raw": "{\"orderId\":\"ORD-TEST-001\"}",
          "rawType": "json",
          "json": "{\"orderId\":\"ORD-TEST-001\"}",
          "urlencoded": "{\"orderId=ORD-TEST-001\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 200)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_release_400",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/release",
        "body": {
          "mode": "json",
          "raw": "{\"orderId\":\"ORD-TEST-001\"}",
          "rawType": "json",
          "json": "{\"orderId\":\"ORD-TEST-001\"}",
          "urlencoded": "{\"orderId=ORD-TEST-001\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 400)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_release_401",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": ""
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/release",
        "body": {
          "mode": "json",
          "raw": "{\"orderId\":\"ORD-TEST-001\"}",
          "rawType": "json",
          "json": "{\"orderId\":\"ORD-TEST-001\"}",
          "urlencoded": "{\"orderId=ORD-TEST-001\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 401)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_reserve",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/reserve",
        "body": {
          "mode": "json",
          "raw": "{\"orderId\":\"ORD-TEST-001\",\"quantity\":2,\"sku\":\"SKU-001\"}",
          "rawType": "json",
          "json": "{\"orderId\":\"ORD-TEST-001\",\"quantity\":2,\"sku\":\"SKU-001\"}",
          "urlencoded": "{\"orderId=ORD-TEST-001&quantity=2&sku=SKU-001\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 200)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_reserve_400",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/reserve",
        "body": {
          "mode": "json",
          "raw": "{\"orderId\":\"ORD-TEST-001\",\"quantity\":2,\"sku\":\"SKU-001\"}",
          "rawType": "json",
          "json": "{\"orderId\":\"ORD-TEST-001\",\"quantity\":2,\"sku\":\"SKU-001\"}",
          "urlencoded": "{\"orderId=ORD-TEST-001&quantity=2&sku=SKU-001\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 400)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_reserve_401",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": ""
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/reserve",
        "body": {
          "mode": "json",
          "raw": "{\"orderId\":\"ORD-TEST-001\",\"quantity\":2,\"sku\":\"SKU-001\"}",
          "rawType": "json",
          "json": "{\"orderId\":\"ORD-TEST-001\",\"quantity\":2,\"sku\":\"SKU-001\"}",
          "urlencoded": "{\"orderId=ORD-TEST-001&quantity=2&sku=SKU-001\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 401)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_reserve_404",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/reserve",
        "body": {
          "mode": "json",
          "raw": "{\"orderId\":\"ORD-TEST-001\",\"quantity\":2,\"sku\":\"SKU-001\"}",
          "rawType": "json",
          "json": "{\"orderId\":\"ORD-TEST-001\",\"quantity\":2,\"sku\":\"SKU-001\"}",
          "urlencoded": "{\"orderId=ORD-TEST-001&quantity=2&sku=SKU-001\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 404)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_reserve_409",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/reserve",
        "body": {
          "mode": "json",
          "raw": "{\"orderId\":\"ORD-TEST-001\",\"quantity\":2,\"sku\":\"SKU-001\"}",
          "rawType": "json",
          "json": "{\"orderId\":\"ORD-TEST-001\",\"quantity\":2,\"sku\":\"SKU-001\"}",
          "urlencoded": "{\"orderId=ORD-TEST-001&quantity=2&sku=SKU-001\"}"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 409)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_get_sku",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/SKU-001",
        "body": {
          "mode": "raw"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 200)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_get_sku_401",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": ""
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/SKU-001",
        "body": {
          "mode": "raw"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 401)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_get_sku_404",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/wms/inventory/SKU-001",
        "body": {
          "mode": "raw"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 404)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_get_reservation",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": "{{baseUrl}}/api/wms/reservations/ORD-TEST-001",
        "body": {
          "mode": "raw"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 200)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    },
    {
      "name": "thanh_sao_get_reservation_401",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": ""
          }
        ],
        "url": "{{baseUrl}}/api/wms/reservations/ORD-TEST-001",
        "body": {
          "mode": "raw"
        }
      },
      "event": [
        {
          "listen": "test",
          "script": {
            "exec": [
              "pm.test(pm.response.status === 401)"
            ],
            "type": "text/javascript"
          }
        }
      ]
    }
  ]
}
```
