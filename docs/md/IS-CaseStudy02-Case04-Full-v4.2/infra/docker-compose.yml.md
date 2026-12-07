<!-- Nguồn trong zip: infra/docker-compose.yml -->

```yaml
# Ha tang + 4 microservice, tat ca chay trong Docker (cach khuyen nghi).
# Chay:  copy .env.example .env  ->  docker compose up -d --build
services:
  postgres:
    image: postgres:16-alpine
    container_name: cs02-postgres
    restart: unless-stopped
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    ports:
      - "5433:5432" # 5433 de tranh dung Postgres local (neu co)
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./postgres/init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 5s
      timeout: 5s
      retries: 10

  rabbitmq:
    image: rabbitmq:3-management
    container_name: cs02-rabbitmq
    restart: unless-stopped
    environment:
      RABBITMQ_DEFAULT_USER: ${RABBITMQ_USER}
      RABBITMQ_PASSWORD: ${RABBITMQ_PASSWORD}
      RABBITMQ_DEFAULT_PASS: ${RABBITMQ_PASSWORD}
    ports:
      - "5672:5672"   # AMQP
      - "15672:15672" # Management UI
    healthcheck:
      test: ["CMD", "rabbitmq-diagnostics", "-q", "ping"]
      interval: 10s
      timeout: 5s
      retries: 10

  wms-system:
    build: ../services/wms-system
    container_name: cs02-wms
    restart: unless-stopped
    environment:
      PORT: 3001
      PGHOST: postgres
      PGUSER: ${POSTGRES_USER}
      PGPASSWORD: ${POSTGRES_PASSWORD}
      PGDATABASE: wms_db
      RABBITMQ_URL: amqp://${RABBITMQ_USER}:${RABBITMQ_PASSWORD}@rabbitmq:5672
      JWT_SECRET: ${JWT_SECRET}
    depends_on:
      postgres: { condition: service_healthy }
      rabbitmq: { condition: service_healthy }

  crm-system:
    build: ../services/crm-system
    container_name: cs02-crm
    restart: unless-stopped
    environment:
      PORT: 3002
      PGHOST: postgres
      PGUSER: ${POSTGRES_USER}
      PGPASSWORD: ${POSTGRES_PASSWORD}
      PGDATABASE: crm_db
      RABBITMQ_URL: amqp://${RABBITMQ_USER}:${RABBITMQ_PASSWORD}@rabbitmq:5672
      ALLOW_TEST_ENDPOINTS: "true"
      JWT_SECRET: ${JWT_SECRET}
    depends_on:
      postgres: { condition: service_healthy }
      rabbitmq: { condition: service_healthy }

  tms-system:
    build: ../services/tms-system
    container_name: cs02-tms
    restart: unless-stopped
    environment:
      PORT: 3003
      PGHOST: postgres
      PGUSER: ${POSTGRES_USER}
      PGPASSWORD: ${POSTGRES_PASSWORD}
      PGDATABASE: tms_db
      RABBITMQ_URL: amqp://${RABBITMQ_USER}:${RABBITMQ_PASSWORD}@rabbitmq:5672
      JWT_SECRET: ${JWT_SECRET}
    depends_on:
      postgres: { condition: service_healthy }
      rabbitmq: { condition: service_healthy }

  order-process:
    build: ../services/order-process
    container_name: cs02-order
    restart: unless-stopped
    environment:
      PORT: 3004
      PGHOST: postgres
      PGUSER: ${POSTGRES_USER}
      PGPASSWORD: ${POSTGRES_PASSWORD}
      PGDATABASE: order_db
      RABBITMQ_URL: amqp://${RABBITMQ_USER}:${RABBITMQ_PASSWORD}@rabbitmq:5672
      WMS_URL: http://wms-system:3001
      CRM_URL: http://crm-system:3002
      TMS_URL: http://tms-system:3003
      ALLOW_TEST_ENDPOINTS: "true"
      JWT_SECRET: ${JWT_SECRET}
    depends_on:
      postgres: { condition: service_healthy }
      rabbitmq: { condition: service_healthy }
      wms-system: { condition: service_started }
      crm-system: { condition: service_started }
      tms-system: { condition: service_started }

  auth-service:
    build: ../services/auth-service
    container_name: cs02-auth
    restart: unless-stopped
    environment:
      PORT: 3006
      JWT_SECRET: ${JWT_SECRET}
      AUTH_ADMIN_USER: ${AUTH_ADMIN_USER:-admin}
      AUTH_ADMIN_PASSWORD: ${AUTH_ADMIN_PASSWORD:-admin123}

  api-gateway:
    image: nginx:1.27-alpine
    container_name: cs02-gateway
    restart: unless-stopped
    ports:
      - "8080:80"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      order-process: { condition: service_started }
      wms-system: { condition: service_started }
      crm-system: { condition: service_started }
      tms-system: { condition: service_started }
      auth-service: { condition: service_started }

  dashboard:
    build: ../services/dashboard
    container_name: cs02-dashboard
    restart: unless-stopped
    ports:
      - "3000:3000"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
    environment:
      PORT: 3000
      GATEWAY_URL: http://api-gateway
      WMS_URL: http://wms-system:3001
      CRM_URL: http://crm-system:3002
      TMS_URL: http://tms-system:3003
      ORDER_URL: http://order-process:3004
      RABBITMQ_API: http://rabbitmq:15672/api
      RABBITMQ_USER: ${RABBITMQ_USER}
      RABBITMQ_PASSWORD: ${RABBITMQ_PASSWORD}
      AI_SERVICE_URL: http://ai-service:3005
      TMS_CONTAINER: cs02-tms
      GATEWAY_CONTAINER: cs02-gateway
      AUTH_ADMIN_USER: ${AUTH_ADMIN_USER:-admin}
      AUTH_ADMIN_PASSWORD: ${AUTH_ADMIN_PASSWORD:-admin123}
    depends_on:
      rabbitmq: { condition: service_healthy }
      api-gateway: { condition: service_started }
      order-process: { condition: service_started }
      ai-service: { condition: service_started }

  ai-service:
    build: ../services/ai-service
    container_name: cs02-ai
    restart: unless-stopped
    ports:
      - "3005:3005"
    environment:
      PORT: 3005
      OLLAMA_URL: ${OLLAMA_URL:-}
      OLLAMA_MODEL: ${OLLAMA_MODEL:-llama3.2}
      LLM_API_URL: ${LLM_API_URL:-}
      LLM_API_KEY: ${LLM_API_KEY:-}
      LLM_MODEL: ${LLM_MODEL:-gpt-4o-mini}
      JWT_SECRET: ${JWT_SECRET}

volumes:
  pgdata:
```
