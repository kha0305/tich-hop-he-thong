<!-- Nguồn: Case_Study_Omnichannel_Retail_Integration.docx -->

CASE STUDY
OMNICHANNEL RETAIL INTEGRATION

1. CONTEXT

1.1. Business Scale

ABC Retail Company is a retail enterprise in Vietnam operating 15 branches, over 250 retail stores, and 15 e-commerce websites.

1.2. Existing Systems (Legacy Systems)

The company is currently running 5 independent systems:

CRM (Customer Relationship Management): Manages customer information and reward points.

WMS (Warehouse Management System): Manages the central warehouse and inventory.

POS (Point of Sale): Sales system at retail stores.

TMS (Transportation Management System): Manages delivery and shipping carriers.

E-commerce Stores: Online sales websites for each branch.

1.3. Current Situation & Objectives

Current Situation: Chaotic point-to-point connections, taking over 30 days to launch a new sales channel, with order processing speed bottlenecked at only 25 orders per hour.

The Chief Executive Officer (CEO) wants to:

Create a unified, scalable integration platform to connect all systems.

Enable real-time integration between sales channels and logistics systems.

Integrate AI to automate and optimize processes.

Reduce time-to-market for new products and services.

Therefore, the CEO has engaged a software development team (in this course, each student group acts as a software development team).

Objective: The development team (each student group) needs to build a Unified Integration Platform that enables:

Real-time connections among Sales Channels, WMS, TMS, and CRM.

Automated order processing and inventory synchronization.

AI integration for automated testing, data mapping, and error log analysis (simple AIOps).

Infrastructure Cost: 0 VND (using 100% Open Source & Free Tier / Local tools).

2. ENVIRONMENT PREPARATION & CORE TECH STACK (OPTIMIZED)

To prevent resource overload, the project standardizes on a core technology stack that is easy to install and runs smoothly on personal machines:

API Gateway: Kong Gateway (Open Source), Ocelot (.NET), Spring Cloud Gateway, or Express Gateway.

Message Broker (Asynchronous): RabbitMQ or Apache Kafka (running via Docker).

Integration Middleware: (MuleSoft is excluded due to high cost and intensive DevOps requirements)

Use Node.js (NestJS/Express), Java (Spring Boot), or Python (FastAPI) to write a custom Integration Service (Light ESB / Orchestrator).

Supports Transformation (JSON-to-JSON, XML-to-JSON) and Routing.

Legacy System Simulation (Replacing SAP ERP): Write Mock Services (REST/gRPC) using JSON-Server, Prism, or WireMock.

Containerization: Docker & Docker Compose (Omitting heavy Kubernetes; a single docker-compose.yml file is used to spin up the entire system).

AI Tooling (Local / Free Tier): OpenAI API (GPT-4o mini – extremely low cost / free credits) or Ollama (running Llama 3 / Phi-3 locally) + LangChain / Python Script.

3. IMPLEMENTATION CONTENT & DETAILED INSTRUCTIONS

CASE STUDY 1: INTEGRATION SYSTEM LIFECYCLE – 3 Weeks

Current System Analysis

Student Tasks:
• Draw a diagram of the current Point-to-Point architecture highlighting bottlenecks and risks.
• Write a Project Proposal document recommending an integration solution.

Detailed Guidance:
• Tooling: Use Draw.io or Mermaid.js to draw diagrams.
• AI Utilization: Enter prompts into ChatGPT/Claude to generate a proposal document outline (e.g., "I am writing a proposal to migrate a retail integration system from Point-to-Point to Event-Driven. Please suggest an outline of the main sections...").

Target Architecture Design

Students will combine 3 standard architectural patterns:

API-led Connectivity (3 Layers):
• System APIs: Encapsulate raw data from CRM, WMS, TMS, and POS.
• Process APIs: Handle business logic (e.g., Order Processing = Check Inventory + Create Order + Deduct Loyalty Points).
• Experience APIs: Deliver optimized data to Web/Mobile Apps.

Event-Driven Architecture (EDA): Use RabbitMQ/Kafka to publish events when new orders are placed (order.created) or payments succeed (payment.completed).

Global API Gateway: Serves as a centralized entryway providing security, routing, and rate limiting.

Detailed Guidance: Draw an overall System Architecture Diagram illustrating data flows from Client → API Gateway → Integration Layer / Event Broker → Target Services (CRM, WMS, TMS).

CASE STUDY 2: INTEGRATION PATTERNS & TECHNOLOGY SELECTION – 3 Weeks

Selected Integration Patterns: Presentation Integration, Data Integration, Functional Integration.

Students will choose Data Integration and Functional Integration to implement 3 core techniques:

2.1. Synchronous Integration

Use Case: Real-time stock queries, user authentication.
Processing Flow: Client → API Gateway → Process API (Inventory Service) → System API (WMS) → Returns result directly.

Detailed Guidance:

Define APIs using OpenAPI 3.0 (Swagger).

Configure Rate Limiting on the API Gateway (e.g., max 100 requests/minute per Client IP) to prevent system congestion.

2.2. Asynchronous Integration

Use Case: Order Processing Pipeline.
Processing Flow:
• E-commerce creates an order successfully → Sends request to Order Service.
• Order Service publishes an order.created event to RabbitMQ/Kafka Exchange/Topic.
• Independent services subscribe to the event and process in parallel:
   - Payment Service: Awaits payment completion.
   - WMS Service: Reserves inventory in the warehouse.
   - Notification Service: Sends notifications via Zalo/Email to the customer.

Detailed Guidance:

Apply the Dead Letter Queue (DLQ) pattern: If the WMS Service fails to deduct stock, the message is pushed to the DLQ for retry after 3 failed attempts, preventing order data loss.

2.3. Batch Integration

Use Case: Daily end-of-day synchronization of the product catalog from the master system (PIM/Legacy Database) to 15 E-commerce sites.

Detailed Guidance:

Write a Cron Job (Node.js/Python script) set to run at 00:00.

Read data files (products.csv or products.json), split them into batches of 100 records (batch_size: 100), and push data via REST API to branch databases.

CASE STUDY 3: BUILDING A COMPLETE & SECURE INTEGRATION SYSTEM – 3 Weeks

3.1. Legacy System Simulation (Mocking)

Complex ERP system installation is NOT required.

Use JSON-Server or create simple Express.js / FastAPI applications providing 3 Mock APIs:
• WMS Mock API: GET /api/v1/wms/inventory/{sku}
• TMS Mock API: POST /api/v1/tms/shipments
• CRM Mock API: PUT /api/v1/crm/customers/{id}/points

3.2. Integration System Security

Authentication: Use JWT (JSON Web Token). The API Gateway verifies the token in the HTTP Header Authorization: Bearer <token> before forwarding requests to internal microservices.

Service-to-Service Security: Use simple API Keys or Basic Auth for communications between the Integration Service and Mock Legacy Systems.

3.3. Packaging and Deployment with Docker Compose

Create a single docker-compose.yml file containing all containers: kong-gateway, rabbitmq, integration-service, mock-wms, mock-tms, mock-crm.

Running docker-compose up -d brings up the entire integrated environment locally.

CASE STUDY 4: AI-ASSISTED INTEGRATION – 3 to 4 Weeks

4.1. AI-Assisted API Design & Data Mapping (Mandatory)

Application: Automatically map non-standard legacy POS data structures (XML or legacy JSON) to a standardized REST API JSON schema.

Detailed Guidance: Write a short Python script connecting to an LLM API (or local Ollama).

4.2. AI-Assisted Integration Testing & Incident Analysis (Optional for Higher Grades)

Application 1 (Test Generation): Pass an OpenAPI Swagger file into a Prompt → AI automatically generates Postman Collections or PyTest test cases.

Application 2 (Simple AIOps Assistant): Instead of AWS Bedrock/CloudWatch, write a script that reads the error.log file from a Docker Container. Send the latest 20 log lines to the LLM to analyze error root causes (e.g., "RabbitMQ connection lost" or "Mock WMS Timeout") and suggest remediation steps.

4. TEST SCENARIOS

5. CEO REQUIREMENTS & MONITORING DASHBOARD

The CEO requires a centralized Dashboard to track, test, and monitor integration scenarios (Order placement, Real-time Stock Check, Rate Limiting, Dead Letter Queue, AI Data Mapping, System Health). We will design a Monitoring & Testing Dashboard System (SI Monitoring Dashboard).

Dashboard Integration Approach

Event/Metric-driven Collection: Services export log, metric, and event data to the Dashboard instead of the Dashboard directly querying individual legacy databases.

Dual-Mode Support:
• Real-time Monitoring Mode: Displays container health, RabbitMQ message counts, error rates, and event logs.
• Interactive Scenario Testing Mode: Allows the CEO/Tester to click buttons on the Dashboard to trigger scenarios automatically.

Tech Stack for Dashboard

Frontend Dashboard (CEO UI): React.js / Vue.js, or HTML + TailwindCSS + Chart.js (or pre-configured Grafana). Displays throughput charts, Service Status (Up/Down), DLQ tables, and Scenario Trigger panels.

Dashboard Backend / Test Runner: Node.js (Express) or Python (FastAPI). Connects via WebSocket/SSE, queries RabbitMQ Management API, Docker Engine API, and triggers scenario test HTTP requests.

Dashboard Docker Integration (docker-compose.yml)

6. RECOMMENDED TECH STACK SUMMARY TABLE

| Note Uses lightweight AI techniques using Python Script + OpenAI API/Ollama |

| --- |

| Input (Legacy POS Data): {"MA_SP": "SKU123", "SOLUONG": 5, "GIABAN": 150000}  Prompt: "Convert this legacy payload into standard Canonical Data Model for Order Service."  Output (Standardized JSON): {"sku": "SKU123", "quantity": 5, "unitPrice": 150000} |

| --- |

| Scoring Each successfully completed scenario accounts for 2.0 / 10.0 points of the overall project grade. |

| --- |

| Scenario | Workflow | Passing Criteria |

| --- | --- | --- |

| Scenario 1: Successful Order Placement (2.0 pts) | 1. Client sends POST /api/v1/orders via API Gateway. 2. Integration Layer calls Sync API to Mock WMS to check inventory. 3. If stock available → Publish order.created event to RabbitMQ. 4. Consumer receives event → Calls Mock TMS to create shipment. | Order is processed, and data appears completely in logs of both TMS and RabbitMQ Management Dashboard. |

| Scenario 2: Real-time Stock Lookup (2.0 pts) | 1. Client sends GET /api/v1/products/{id}/stock. 2. API Gateway executes JWT auth and checks Rate Limits. 3. Returns inventory results in <200ms. | Sending 20 continuous req/sec blocks excess traffic and returns HTTP 429 Too Many Requests. |

| Scenario 3: Error Handling & DLQ (2.0 pts) | 1. Intentionally stop mock-tms container. 2. Place new order to trigger order.created. 3. Consumer fails to reach TMS → Retries 3x → Pushes to DLQ. | System does not crash; error messages safely preserved in DLQ on RabbitMQ Interface. |

| Scenario 4: AI Data Mapping (2.0 pts) | 1. Run LLM-integrated Python script. 2. Input sample non-standard XML/JSON data from legacy POS system. | Script returns correct standard JSON structure defined for new REST API. |

| Scenario 5: Packaging & Docker Compose (2.0 pts) | 1. Instructor executes docker-compose down -v and docker-compose up --build. | All services start successfully and auto-connect without IP/Port errors. |

| version: '3.8' services:   # --- MONITORING LAYER ---   dashboard-service:     build: ./dashboard-backend     ports:       - "3000:3000" # CEO Dashboard UI accessible at http://localhost:3000     volumes:       - /var/run/docker.sock:/var/run/docker.sock     environment:       - RABBITMQ_API=http://rabbitmq:15672/api       - GATEWAY_URL=http://kong-gateway:8000     depends_on:       - rabbitmq       - kong-gateway    # --- GATEWAY & BROKER LAYER ---   kong-gateway:     image: kong:latest     ports:       - "8000:8000"   rabbitmq:     image: rabbitmq:3-management     ports:       - "5672:5672"       - "15672:15672"    # --- INTEGRATION & MOCK SERVICES ---   integration-service:     build: ./integration-service     ports:       - "4000:4000"   mock-wms:     build: ./mock-wms   mock-tms:     build: ./mock-tms |

| --- |

| System Layer | Selected Technology (Free & Lightweight) | Deployment Method |

| --- | --- | --- |

| API Gateway | Kong Gateway / Ocelot (.NET) | Runs via Docker |

| Message Broker | RabbitMQ (includes Web Management UI) | Runs via Docker |

| Integration Service | Node.js (NestJS/Express) or Python (FastAPI) | Custom code |

| Mock Legacy Systems | JSON-Server / WireMock / Express.js | Native code / JSON Config |

| Database | PostgreSQL / MongoDB / Redis | Runs via Docker |
