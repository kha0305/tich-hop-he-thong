import json
import logging
import os
import threading

import pika

from app.db import cancel_shipment_idempotent, create_shipment_idempotent

logger = logging.getLogger("mock-tms.consumer")

EXCHANGE_NAME = "abc.orders"
DLX_NAME = "dlx.orders"
QUEUE_NAME = "q.tms.shipment-create"
QUEUE_FAILED = "q.tms.order-failed"
DLQ_NAME = "q.dlq.orders"
MAX_RETRY = 3

_fail_lock = threading.Lock()
_fail_remaining = 0


def arm_fail_next(attempts: int = 4) -> int:
    global _fail_remaining
    with _fail_lock:
        _fail_remaining = max(0, min(int(attempts), 20))
        return _fail_remaining


def _consume_fail_slot() -> bool:
    global _fail_remaining
    with _fail_lock:
        if _fail_remaining <= 0:
            return False
        _fail_remaining -= 1
        return True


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
        logger.warning("TMS retry %d/%d queue=%s err=%s", retry + 1, MAX_RETRY, queue_name, exc)
        return
    headers["x-error"] = str(exc)[:200]
    ch.basic_publish(
        exchange=DLX_NAME,
        routing_key=queue_name,
        body=body,
        properties=pika.BasicProperties(delivery_mode=2, content_type="application/json", headers=headers),
    )
    logger.error("TMS sent message to DLQ after %d retries queue=%s err=%s", MAX_RETRY, queue_name, exc)


def declare_topology(channel: pika.adapters.blocking_connection.BlockingChannel) -> None:
    channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type="topic", durable=True)
    channel.exchange_declare(exchange=DLX_NAME, exchange_type="topic", durable=True)
    channel.queue_declare(queue=DLQ_NAME, durable=True)
    channel.queue_bind(queue=DLQ_NAME, exchange=DLX_NAME, routing_key="#")
    for q_name, r_key in ((QUEUE_NAME, "order.created"), (QUEUE_FAILED, "order.failed")):
        channel.queue_declare(queue=q_name, durable=True, arguments={"x-dead-letter-exchange": DLX_NAME})
        channel.queue_bind(queue=q_name, exchange=EXCHANGE_NAME, routing_key=r_key)


def handle_order_created(body: bytes) -> dict:
    if _consume_fail_slot():
        raise RuntimeError("Simulated TMS downstream failure for DLQ test")
    event = json.loads(body.decode("utf-8"))
    data = event["data"]
    return create_shipment_idempotent(
        order_id=data["order_id"],
        store_id=data["store_id"],
        customer_id=data["customer_id"],
        event_id=event["event_id"],
    )


def handle_order_failed(body: bytes) -> dict | None:
    event = json.loads(body.decode("utf-8"))
    return cancel_shipment_idempotent(order_id=event["data"]["order_id"], event_id=event["event_id"])


def _consume_queue(channel, queue_name: str, handler) -> None:
    def _on_message(ch, method, properties, body):
        try:
            logger.info("TMS processed queue=%s result=%s", queue_name, handler(body))
        except Exception as exc:
            retry_or_dlq(ch, queue_name, properties, body, exc)
        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(queue=queue_name, on_message_callback=_on_message)


def start_consumer_thread(stop_event: threading.Event) -> threading.Thread:
    def _run() -> None:
        amqp_url = os.environ.get("RABBITMQ_URL", "")
        if not amqp_url:
            return
        while not stop_event.is_set():
            try:
                connection = pika.BlockingConnection(pika.URLParameters(amqp_url))
                channel = connection.channel()
                declare_topology(channel)
                channel.basic_qos(prefetch_count=10)
                _consume_queue(channel, QUEUE_NAME, handle_order_created)
                _consume_queue(channel, QUEUE_FAILED, handle_order_failed)
                while not stop_event.is_set():
                    connection.process_data_events(time_limit=1)
                connection.close()
            except Exception as exc:
                logger.warning("TMS RabbitMQ reconnecting after error: %s", exc)
                stop_event.wait(2)

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    return thread
