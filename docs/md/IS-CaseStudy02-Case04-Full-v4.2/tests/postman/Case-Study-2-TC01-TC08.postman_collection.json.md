<!-- Nguồn trong zip: tests/postman/Case-Study-2-TC01-TC08.postman_collection.json -->

```json
{
 "info": {
  "_postman_id": "2862656b-6086-4f40-b357-66336c4463f3",
  "name": "Case Study 02 - TC01-TC08 (Ban Chuan)",
  "description": "Bo kiem thu Postman cho Case Study 02 - Tich hop he thong ban le da kenh (SE445).\n\nCac buoc chuan bi truoc khi chay (trong thu muc infra):\n1. docker compose down -v\n2. docker compose up -d --build\n3. Cho khoang 20-30 giay de ca 7 container (Postgres, RabbitMQ, Nginx, WMS, CRM, TMS, Order-Process) hoan tat khoi dong.\n\nThu tu thuc hien: Chay lan luot cac request tu tren xuong duoi.",
  "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
 },
 "variable": [
  {
   "key": "baseUrl",
   "value": "http://127.0.0.1:8080",
   "type": "string"
  },
  {
   "key": "orderId",
   "value": "",
   "type": "string"
  },
  {
   "key": "orderId2",
   "value": "",
   "type": "string"
  },
  {
   "key": "token",
   "value": "",
   "type": "string"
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
    "body": {
     "mode": "raw",
     "raw": "{\n  \"username\": \"admin\",\n  \"password\": \"admin123\"\n}"
    },
    "url": {
     "raw": "{{baseUrl}}/api/auth/login",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "auth",
      "login"
     ]
    },
    "description": "Dang nhap lay JWT (Case Study 03, muc 3.2). Chay request nay TRUOC TIEN: script test se luu token vao bien collection {{token}}, cac request sau tu gan header Authorization: Bearer {{token}}. Tai khoan demo: admin / admin123."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Luu token vao bien collection\", function () {",
       "    var token = pm.response.json().token;",
       "    pm.expect(token).to.be.a(\"string\");",
       "    pm.collectionVariables.set(\"token\", token);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "00 - Kiem tra ket noi Gateway (Health Check)",
   "request": {
    "method": "GET",
    "header": [],
    "url": {
     "raw": "{{baseUrl}}/api/wms/health",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "wms",
      "health"
     ]
    },
    "description": "Kiem tra ket noi toi WMS System API thong qua Gateway theo muc 5.3 trong tai lieu huong dan."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Trang thai dich vu ok\", function () {",
       "    pm.expect(pm.response.json().status).to.eql(\"ok\");",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC01 - Tao don thanh cong",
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
    "body": {
     "mode": "raw",
     "raw": "{\n  \"customerId\": \"CUS-001\",\n  \"items\": [\n    {\n      \"sku\": \"SKU-001\",\n      \"quantity\": 2\n    }\n  ]\n}"
    },
    "url": {
     "raw": "{{baseUrl}}/api/orders/",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "orders",
      ""
     ]
    },
    "description": "Kich ban tao don hang thanh cong: du hang ton kho, request hop le. Mong doi tra ve HTTP 202 Accepted cung ma orderId."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 202 Accepted\", function () {",
       "    pm.response.to.have.status(202);",
       "});",
       "const j = pm.response.json();",
       "pm.test(\"Co orderId hop le bat dau bang ORD-\", function () {",
       "    pm.expect(j.orderId).to.be.a(\"string\");",
       "    pm.expect(j.orderId).to.match(/^ORD-/);",
       "});",
       "pm.collectionVariables.set(\"orderId\", j.orderId);"
      ]
     }
    }
   ]
  },
  {
   "name": "TC01 - Tra cuu don (doi 3 giay roi gui)",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/orders/{{orderId}}",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "orders",
      "{{orderId}}"
     ]
    },
    "description": "Doi 2-3 giay de ca 3 consumer WMS, CRM va TMS xu ly bat dong bo. Mong doi don chuyen sang trang thai CONFIRMED."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "const j = pm.response.json();",
       "pm.test(\"Don hang o trang thai CONFIRMED\", function () {",
       "    pm.expect(j.status).to.eql(\"CONFIRMED\");",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC01 - Kiem tra ton kho (20 -> 18)",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/wms/inventory/SKU-001",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "wms",
      "inventory",
      "SKU-001"
     ]
    },
    "description": "Kiem tra ton kho cua SKU-001 giam tu 20 xuong 18."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Ton kho con lai dung 18\", function () {",
       "    pm.expect(pm.response.json().available).to.eql(18);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC01 - Kiem tra diem (300)",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/crm/customers/CUS-001",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "crm",
      "customers",
      "CUS-001"
     ]
    },
    "description": "Kiem tra diem tich luy cua khach hang CUS-001 duoc cong 300 diem (tong tien 300.000 / 1.000)."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Diem tich luy bang 300\", function () {",
       "    pm.expect(pm.response.json().points).to.eql(300);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC01 - Kiem tra van don",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/tms/shipments/{{orderId}}",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "tms",
      "shipments",
      "{{orderId}}"
     ]
    },
    "description": "Kiem tra van don giao hang duoc tao boi TMS System o trang thai PENDING_PICKUP."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Van don o trang thai PENDING_PICKUP\", function () {",
       "    pm.expect(pm.response.json().status).to.eql(\"PENDING_PICKUP\");",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC02 - Dat vuot ton kho",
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
    "body": {
     "mode": "raw",
     "raw": "{\n  \"customerId\": \"CUS-001\",\n  \"items\": [\n    {\n      \"sku\": \"SKU-001\",\n      \"quantity\": 100\n    }\n  ]\n}"
    },
    "url": {
     "raw": "{{baseUrl}}/api/orders/",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "orders",
      ""
     ]
    },
    "description": "Dat so luong 100 vuot qua ton kho hien co. Mong doi: HTTP 409 Conflict, ma loi INSUFFICIENT_STOCK, khong phat su kien."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 409 Conflict\", function () {",
       "    pm.response.to.have.status(409);",
       "});",
       "pm.test(\"Ma loi INSUFFICIENT_STOCK\", function () {",
       "    pm.expect(pm.response.json().error).to.eql(\"INSUFFICIENT_STOCK\");",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC02 - Kiem tra ton kho khong doi (18)",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/wms/inventory/SKU-001",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "wms",
      "inventory",
      "SKU-001"
     ]
    },
    "description": "Xac nhan ton kho van giu nguyen la 18 sau khi don dat vuot ton kho bi tu choi."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Ton kho van giu nguyen 18\", function () {",
       "    pm.expect(pm.response.json().available).to.eql(18);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC03 - Thieu customerId",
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
    "body": {
     "mode": "raw",
     "raw": "{\n  \"items\": [\n    {\n      \"sku\": \"SKU-001\",\n      \"quantity\": 1\n    }\n  ]\n}"
    },
    "url": {
     "raw": "{{baseUrl}}/api/orders/",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "orders",
      ""
     ]
    },
    "description": "Gui request tao don thieu truong customerId. Mong doi: HTTP 400 Bad Request, khong ghi nhan don."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 400 Bad Request\", function () {",
       "    pm.response.to.have.status(400);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC03 - Items rong",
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
    "body": {
     "mode": "raw",
     "raw": "{\n  \"customerId\": \"CUS-001\",\n  \"items\": []\n}"
    },
    "url": {
     "raw": "{{baseUrl}}/api/orders/",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "orders",
      ""
     ]
    },
    "description": "Gui request tao don voi danh sach mat hang rong. Mong doi: HTTP 400 Bad Request."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 400 Bad Request\", function () {",
       "    pm.response.to.have.status(400);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC04 - SKU khong ton tai",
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
    "body": {
     "mode": "raw",
     "raw": "{\n  \"customerId\": \"CUS-001\",\n  \"items\": [\n    {\n      \"sku\": \"SKU-999\",\n      \"quantity\": 1\n    }\n  ]\n}"
    },
    "url": {
     "raw": "{{baseUrl}}/api/orders/",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "orders",
      ""
     ]
    },
    "description": "Gui request voi ma hang hoa khong co trong danh muc. Mong doi: HTTP 404 Not Found, ma loi SKU_NOT_FOUND, khong phat su kien."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 404 Not Found\", function () {",
       "    pm.response.to.have.status(404);",
       "});",
       "pm.test(\"Ma loi SKU_NOT_FOUND\", function () {",
       "    pm.expect(pm.response.json().error).to.eql(\"SKU_NOT_FOUND\");",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC05 - Tam dung CRM consumer",
   "request": {
    "method": "POST",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/crm/test/pause-consumer",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "crm",
      "test",
      "pause-consumer"
     ]
    },
    "description": "Mo phong su co CRM consumer bi ngung hoat dong. Message se nam lai trong RabbitMQ queue."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "const j = pm.response.json();",
       "pm.test(\"Consumer da tam dung thanh cong\", function () {",
       "    pm.expect(j.paused === true || j.ok === true).to.be.true;",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC05 - Tao don khi CRM dung",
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
    "body": {
     "mode": "raw",
     "raw": "{\n  \"customerId\": \"CUS-001\",\n  \"items\": [\n    {\n      \"sku\": \"SKU-002\",\n      \"quantity\": 1\n    }\n  ]\n}"
    },
    "url": {
     "raw": "{{baseUrl}}/api/orders/",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "orders",
      ""
     ]
    },
    "description": "Tao don moi cho SKU-002 khi CRM consumer dang tam dung. Mong doi: van tra ve HTTP 202 Accepted, tiep nhan don binh thuong."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Don hang van duoc tiep nhan voi HTTP 202\", function () {",
       "    pm.response.to.have.status(202);",
       "});",
       "const j = pm.response.json();",
       "pm.test(\"Co orderId hop le\", function () {",
       "    pm.expect(j.orderId).to.be.a(\"string\");",
       "});",
       "pm.collectionVariables.set(\"orderId2\", j.orderId);"
      ]
     }
    }
   ]
  },
  {
   "name": "TC05 - Diem chua cong",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/crm/customers/CUS-001",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "crm",
      "customers",
      "CUS-001"
     ]
    },
    "description": "Kiem tra diem cua khach hang CUS-001 van la 300 vi CRM consumer dang tam dung."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Diem van giu nguyen 300 (chua cong)\", function () {",
       "    pm.expect(pm.response.json().points).to.eql(300);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC05 - Chay lai CRM consumer",
   "request": {
    "method": "POST",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/crm/test/resume-consumer",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "crm",
      "test",
      "resume-consumer"
     ]
    },
    "description": "Kich hoat chay lai CRM consumer. Consumer se lay message dang cho trong queue de xu ly."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "const j = pm.response.json();",
       "pm.test(\"Consumer da duoc khoi dong lai\", function () {",
       "    pm.expect(j.resumed === true || j.ok === true).to.be.true;",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC05 - Diem da cong sau khi chay lai",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/crm/customers/CUS-001",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "crm",
      "customers",
      "CUS-001"
     ]
    },
    "description": "Doi khoang 2-3 giay roi gui request. Diem se duoc cong them 80 diem (don 80.000d), tong thanh 380 diem."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Diem da duoc cong thanh 380\", function () {",
       "    pm.expect(pm.response.json().points).to.eql(380);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC05 - Don CONFIRMED sau khi chay lai",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/orders/{{orderId2}}",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "orders",
      "{{orderId2}}"
     ]
    },
    "description": "Xac nhan don hang thu 2 dat trang thai CONFIRMED sau khi tat ca consumer xu ly xong."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Don hang thu 2 dat trang thai CONFIRMED\", function () {",
       "    pm.expect(pm.response.json().status).to.eql(\"CONFIRMED\");",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC06 - Phat lai event da xu ly",
   "request": {
    "method": "POST",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/crm/test/replay-last-event",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "crm",
      "test",
      "replay-last-event"
     ]
    },
    "description": "Phat lai su kien order.created voi dung eventId cua don truoc do de kiem tra tinh Idempotency."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "const j = pm.response.json();",
       "pm.test(\"Phat lai su kien thanh cong\", function () {",
       "    pm.expect(Boolean(j.replayed || j.ok)).to.be.true;",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC06 - Diem khong doi",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/crm/customers/CUS-001",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "crm",
      "customers",
      "CUS-001"
     ]
    },
    "description": "Doi 2 giay roi kiem tra: diem khong bi cong hai lan, van la 380."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Diem khong bi cong trung, van la 380\", function () {",
       "    pm.expect(pm.response.json().points).to.eql(380);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC06 - Ton kho khong doi",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/wms/inventory/SKU-002",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "wms",
      "inventory",
      "SKU-002"
     ]
    },
    "description": "Kiem tra ton kho SKU-002 khong bi tru lan 2, van giu nguyen la 4."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Ton kho SKU-002 van la 4\", function () {",
       "    pm.expect(pm.response.json().available).to.eql(4);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC08 - 25 don dong thoi",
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
    "body": {
     "mode": "raw",
     "raw": "{\n  \"count\": 25,\n  \"sku\": \"SKU-001\"\n}"
    },
    "url": {
     "raw": "{{baseUrl}}/api/test/burst-orders",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "test",
      "burst-orders"
     ]
    },
    "description": "Kiem thu tai dong thoi 25 request tao don SKU-001 (ton kho ban dau 20). He thong tu dong conditional update de chong ban vuot.\nMong doi: dung 20 don thanh cong 202, 5 don bi tu choi 409, ton kho cuoi bang 0, khong bi am."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "const j = pm.response.json();",
       "pm.test(\"Gui du 25 don\", function () {",
       "    pm.expect(j.sent).to.eql(25);",
       "});",
       "pm.test(\"Dung 20 don duoc chap nhan voi HTTP 202\", function () {",
       "    pm.expect(j.accepted202).to.eql(20);",
       "});",
       "pm.test(\"Dung 5 don bi tu choi voi HTTP 409\", function () {",
       "    pm.expect(j.rejected409).to.eql(5);",
       "});",
       "pm.test(\"Ton kho ve dung 0 va khong bi am\", function () {",
       "    pm.expect(j.finalStock).to.eql(0);",
       "});",
       "pm.test(\"Ket qua kiem thu dong thoi hop le\", function () {",
       "    pm.expect(j.ok).to.eql(true);",
       "});"
      ]
     }
    }
   ]
  },
  {
   "name": "TC07 - Huong dan kiem thu thu cong RabbitMQ loi",
   "request": {
    "method": "GET",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ],
    "url": {
     "raw": "{{baseUrl}}/api/orders/health",
     "host": [
      "{{baseUrl}}"
     ],
     "path": [
      "api",
      "orders",
      "health"
     ]
    },
    "description": "Kiem thu TC07 (RabbitMQ khong ket noi duoc) theo muc 5.2 Bang 06 trong PDF:\n1. Reset moi truong: docker compose down -v && docker compose up -d --build (cho 30 giay).\n2. Gui request 'TC01 - Tao don thanh cong' -> Nhan ket qua 202 Accepted (chup man hinh).\n3. Dung RabbitMQ: docker compose stop rabbitmq.\n4. Gui lai request 'TC01 - Tao don thanh cong' -> Mong doi he thong tra ve HTTP 503 BROKER_UNAVAILABLE, khong bao thanh cong gia va tu dong nha hang da giu.\n5. Kiem tra log: docker compose logs order-process --tail 10 -> thay log danh dau don FAILED va nha hang. Kiem tra ton kho SKU-001 van con 20.\n6. Bat lai RabbitMQ: docker compose start rabbitmq (cho den khi healthy).\n7. Khoi dong lai cac service: docker compose restart wms-system crm-system tms-system order-process.\n8. Gui request 'TC01 - Tao don thanh cong' -> Nhan 202 Accepted tro lai binh thuong de chung minh tinh tu phuc hoi."
   },
   "response": [],
   "event": [
    {
     "listen": "test",
     "script": {
      "type": "text/javascript",
      "exec": [
       "pm.test(\"Tra ve HTTP 200 OK\", function () {",
       "    pm.response.to.have.status(200);",
       "});",
       "pm.test(\"Dich vu order-process san sang\", function () {",
       "    pm.expect(pm.response.json().status).to.eql(\"ok\");",
       "});"
      ]
     }
    }
   ]
  }
 ]
}
```
