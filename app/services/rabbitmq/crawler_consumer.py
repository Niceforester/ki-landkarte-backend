import os
import pika
from app.models.rabbitmq_models import (
    CrawlTask,
    CrawlResult,
    Page,
)  # <-- Import Pydantic models

# Retrieve RabbitMQ connection details from environment variables or use default values
rabbitmq_host = os.getenv("RABBITMQ_HOST", "localhost")  # Hostname for rabbitmq server
rabbitmq_user = os.getenv("RABBITMQ_USER", "guest")  # Username for rabbitmq server
rabbitmq_pass = os.getenv("RABBITMQ_PASS", "guest")  # Password for rabbitmq server

# Create credentials using the retrieved username and password
credentials = pika.PlainCredentials(rabbitmq_user, rabbitmq_pass)

# Set up connection parameters with the host and credentials
parameters = pika.ConnectionParameters(host=rabbitmq_host, credentials=credentials)

# Establish a blocking connection to the RabbitMQ server
connection = pika.BlockingConnection(parameters)

# Create channel within connection
channel = connection.channel()

# Declare durable queues named "crawler_input_queue" and "crawler_result_queue"
# Durable queues survive server restarts
channel.queue_declare(queue="crawler_input_queue", durable=True)
channel.queue_declare(queue="crawler_result_queue", durable=True)


def crawl_callback(ch, method, properties, body):
    """
    Callback function to process crawl tasks from the input queue,
    simulate a crawl result, and send it to the result queue.
    """
    # Deserialize the task from JSON using Pydantic
    task = CrawlTask.parse_raw(body)
    print(f"Crawle: {task.tld}")

    # Simulate crawl result using Pydantic models
    page = Page(
        url=f"http://{task.tld}",
        date="2025-06-07",
        html="<html>Hier steht der HTML-Inhalt</html>",
    )
    result = CrawlResult(tld=task.tld, pages=[page])

    # Publish the simulated crawl result to the crawler_result_queue
    channel.basic_publish(
        exchange="",
        routing_key="crawler_result_queue",
        body=result.json(),
        properties=pika.BasicProperties(delivery_mode=2),
    )

    # Acknowledge the message so it is removed from the queue
    ch.basic_ack(delivery_tag=method.delivery_tag)
    print(f"Crawl-Ergebnis für {task.tld} gesendet.")


# Start consuming messages from the crawler_input_queue using the crawl_callback
channel.basic_consume(queue="crawler_input_queue", on_message_callback=crawl_callback)

print("Warte auf Crawl-Aufträge...")
# Start the consuming loop to process messages
channel.start_consuming()
