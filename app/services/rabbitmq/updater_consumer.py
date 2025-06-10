import os
import pika
import json
from app.models.rabbitmq_models import (
    ExtractorResult,
    CompanyModel,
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
# Declare durable queues for extractor results and updater output
channel.queue_declare(queue="extractor_result_queue", durable=True)
channel.queue_declare(queue="updater_output_queue", durable=True)


def update_callback(ch, method, properties, body):
    """
    Callback function to process extractor results and simulate updating the company model.
    """
    # Use Pydantic v2 method for JSON
    extractor_result = ExtractorResult.model_validate_json(body)
    print(f"Update Company Model für CID: {extractor_result.cid}")

    # Simulate building the company model from the extractor result using Pydantic
    company_model = CompanyModel(
        cid=extractor_result.cid,
        tax_no=extractor_result.tax_no,
        urls=[{"main": extractor_result.pages[0].url, "career": "", "news": ""}],
        last_update=extractor_result.pages[0].date,
    )

    # Print the simulated updated company model using json.dumps
    print("Company Model aktualisiert (simuliert):")
    print(json.dumps(company_model.model_dump(), indent=2, ensure_ascii=False))

    # Acknowledge the message so it is removed from the queue
    ch.basic_ack(delivery_tag=method.delivery_tag)


# Start consuming messages from the extractor_result_queue using the update_callback
channel.basic_consume(
    queue="extractor_result_queue", on_message_callback=update_callback
)

print("Warte auf extrahierte Daten zum Updaten...")
# Start the consuming loop to process messages
channel.start_consuming()
