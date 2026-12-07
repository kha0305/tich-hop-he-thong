import json
import logging
import os
import threading

import pika

from app.db import create_shipment_idempotent

logger = logging.getLogger("mock-tms.consumer")

EXCHANGE_NAME = "abc.orders"
DLX_NAME = "dlx.orders"
QUEUE_NAME = "q.tms.shipment-create"
DLQ_NAME = "q.dlq.orders"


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


def handle_order_created(body: bytes) -> dict:
    event = json.loads(body.decode("utf-8"))
    data = event["data"]
    return create_shipment_idempotent(
        order_id=data["order_id"],
        store_id=data["store_id"],
        customer_id=data["customer_id"],
        event_id=event["event_id"],
    )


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

                def _on_message(ch, method, properties, body):
                    try:
                        shipment = handle_order_created(body)
                        logger.info("TMS created shipment=%s", shipment["shipment_id"])
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                    except Exception as exc:
                        logger.error("TMS failed processing message: %s", exc)
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

                channel.basic_consume(queue=QUEUE_NAME, on_message_callback=_on_message)
                while not stop_event.is_set():
                    connection.process_data_events(time_limit=1)
                connection.close()
            except Exception as exc:
                logger.warning("TMS RabbitMQ reconnecting after error: %s", exc)
                stop_event.wait(2)

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    return thread
