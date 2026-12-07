import json
import logging
import os
import threading
import time

import pika

from app.db import deduct_inventory_idempotent

logger = logging.getLogger("mock-wms.consumer")

EXCHANGE_NAME = "abc.orders"
DLX_NAME = "dlx.orders"
QUEUE_NAME = "q.wms.inventory-update"
DLQ_NAME = "q.dlq.orders"
MAX_RETRY = 3


def retry_or_dlq(ch, queue_name: str, properties, body: bytes, exc: Exception) -> None:
    headers = dict(getattr(properties, "headers", None) or {})
    retry = int(headers.get("x-retry", 0))
    if retry < MAX_RETRY:
        headers["x-retry"] = retry + 1
        ch.basic_publish(
            exchange="",
            routing_key=queue_name,
            body=body,
            properties=pika.BasicProperties(delivery_mode=2, content_type="application/json", headers=headers),
        )
        logger.warning("WMS retry %d/%d queue=%s err=%s", retry + 1, MAX_RETRY, queue_name, exc)
        return
    headers["x-error"] = str(exc)[:200]
    ch.basic_publish(
        exchange=DLX_NAME,
        routing_key=queue_name,
        body=body,
        properties=pika.BasicProperties(delivery_mode=2, content_type="application/json", headers=headers),
    )
    logger.error("WMS sent message to DLQ after %d retries queue=%s err=%s", MAX_RETRY, queue_name, exc)


def declare_topology(channel: pika.adapters.blocking_connection.BlockingChannel) -> None:
    channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type="topic", durable=True)
    channel.exchange_declare(exchange=DLX_NAME, exchange_type="topic", durable=True)
    channel.queue_declare(queue=DLQ_NAME, durable=True)
    channel.queue_bind(queue=DLQ_NAME, exchange=DLX_NAME, routing_key="#")
    channel.queue_declare(
        queue=QUEUE_NAME,
        durable=True,
        arguments={"x-dead-letter-exchange": DLX_NAME},
    )
    channel.queue_bind(queue=QUEUE_NAME, exchange=EXCHANGE_NAME, routing_key="order.created")


def handle_order_created(body: bytes) -> bool:
    event = json.loads(body.decode("utf-8"))
    data = event["data"]
    return deduct_inventory_idempotent(
        event_id=event["event_id"],
        order_id=data["order_id"],
        items=data["items"],
    )


def start_consumer_thread(stop_event: threading.Event) -> threading.Thread:
    def _run() -> None:
        amqp_url = os.environ.get("RABBITMQ_URL", "")
        if not amqp_url:
            return
        while not stop_event.is_set():
            try:
                params = pika.URLParameters(amqp_url)
                connection = pika.BlockingConnection(params)
                channel = connection.channel()
                declare_topology(channel)
                channel.basic_qos(prefetch_count=10)

                def _on_message(ch, method, properties, body):
                    try:
                        applied = handle_order_created(body)
                        logger.info("WMS processed event applied=%s", applied)
                    except Exception as exc:
                        retry_or_dlq(ch, QUEUE_NAME, properties, body, exc)
                    ch.basic_ack(delivery_tag=method.delivery_tag)

                channel.basic_consume(queue=QUEUE_NAME, on_message_callback=_on_message)
                while not stop_event.is_set():
                    connection.process_data_events(time_limit=1)
                connection.close()
            except Exception as exc:
                logger.warning("WMS RabbitMQ reconnecting after error: %s", exc)
                stop_event.wait(2)

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    return thread
