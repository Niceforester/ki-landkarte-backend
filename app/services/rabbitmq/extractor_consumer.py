import os
import pika
from app.models.rabbitmq_models import (
    CrawlResult,
    ExtractorResult,
    Page,
)  # Import Pydantic models

# Retrieve RabbitMQ connection details from environment variables or use default values
rabbitmq_host = os.getenv("RABBITMQ_HOST", "localhost")
rabbitmq_user = os.getenv("RABBITMQ_USER", "guest")
rabbitmq_pass = os.getenv("RABBITMQ_PASS", "guest")

# Create credentials using the retrieved username and password
credentials = pika.PlainCredentials(rabbitmq_user, rabbitmq_pass)
# Set up connection parameters with the host and credentials
parameters = pika.ConnectionParameters(host=rabbitmq_host, credentials=credentials)

# Establish a blocking connection to the RabbitMQ server
connection = pika.BlockingConnection(parameters)
# Create a channel within the connection
channel = connection.channel()
# Declare a durable queue for crawl results
channel.queue_declare(queue="crawler_result_queue", durable=True)
# Declare a durable queue for extractor results
channel.queue_declare(queue="extractor_result_queue", durable=True)


def extract_callback(ch, method, properties, body):
    """
    Callback function to process crawl results and send extractor results.
    """
    # Deserialize the crawl result from JSON using Pydantic
    crawl_result = CrawlResult.parse_raw(body)
    print(f"Extrahiere Daten von {crawl_result.tld}")

    # Simulate extraction and build the extractor result using Pydantic
    page = Page(
        url=crawl_result.pages[0].url,
        date=crawl_result.pages[0].date,
        content="Extrahierte relevante Inhalte...",
    )
    extractor_result = ExtractorResult(
        cid="company123",
        tax_no="123456789",
        pages=[page],
    )

    # Publish the extractor result to the extractor_result_queue
    channel.basic_publish(
        exchange="",
        routing_key="extractor_result_queue",
        body=extractor_result.json(),
        properties=pika.BasicProperties(delivery_mode=2),
    )

    # Acknowledge the message so it is removed from the queue
    ch.basic_ack(delivery_tag=method.delivery_tag)
    print(f"Extractor-Ergebnis für {crawl_result.tld} gesendet.")


# Start consuming messages from the crawler_result_queue using the extract_callback
channel.basic_consume(
    queue="crawler_result_queue", on_message_callback=extract_callback
)

print("Warte auf Crawl-Ergebnisse zum Extrahieren...")
# Start the consuming loop to process messages
channel.start_consuming()
