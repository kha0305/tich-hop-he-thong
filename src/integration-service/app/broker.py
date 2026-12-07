import json
import os
import uuid
from datetime import datetime, timezone

import pika

EXCHANGE_NAME = "abc.orders"
DLX_NAME = "dlx.orders"
DLQ_NAME = "q.dlq.orders"


def publish_order_created(order_payload: dict, correlation_id: str, idempotency_key: str) -> str:
    amqp_url = os.environ["RABBITMQ_URL"]
    event_id = f"evt-{uuid.uuid4()}"
    message = {
        "event_id": event_id,
        "event_type": "order.created",
        "event_version": "1.0",
        "occurred_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "correlation_id": correlation_id,
        "idempotency_key": idempotency_key,
        "source": "integration-service",
        "data": order_payload,
    }
    connection = pika.BlockingConnection(pika.URLParameters(amqp_url))
    try:
        channel = connection.channel()
        channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type="topic", durable=True)
        channel.exchange_declare(exchange=DLX_NAME, exchange_type="topic", durable=True)
        channel.queue_declare(queue=DLQ_NAME, durable=True)
        channel.queue_bind(queue=DLQ_NAME, exchange=DLX_NAME, routing_key="#")
        channel.basic_publish(
            exchange=EXCHANGE_NAME,
            routing_key="order.created",
            body=json.dumps(message, ensure_ascii=False).encode("utf-8"),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
                correlation_id=correlation_id,
                message_id=event_id,
            ),
        )
    finally:
        connection.close()
    return event_id
