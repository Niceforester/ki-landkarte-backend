import os
import pika
from app.models.rabbitmq_models import CrawlTask  # Import the Pydantic model

# Retrieve RabbitMQ connection details from environment variables or use default values
rabbitmq_host = os.getenv("RABBITMQ_HOST", "localhost")  # Hostname for RabbitMQ server
rabbitmq_user = os.getenv("RABBITMQ_USER", "guest")  # Username for RabbitMQ server
rabbitmq_pass = os.getenv("RABBITMQ_PASS", "guest")  # Password for RabbitMQ server

# Create credentials using the retrieved username and password
credentials = pika.PlainCredentials(rabbitmq_user, rabbitmq_pass)

# Set up connection parameters with the host and credentials
parameters = pika.ConnectionParameters(host=rabbitmq_host, credentials=credentials)

# Establish a blocking connection to the RabbitMQ server
connection = pika.BlockingConnection(parameters)

# Create a channel within the connection
channel = connection.channel()

# Declare a durable queue named "crawler_input_queue"
# Durable queues survive server restarts
channel.queue_declare(queue="crawler_input_queue", durable=True)

# Define a list of tasks to be sent to the queue using the Pydantic model
tasks = [CrawlTask(tld="example.com"), CrawlTask(tld="anotherdomain.org")]

# Iterate over each task in the tasks list
for task in tasks:
    # Serialize the task to a JSON string using the Pydantic model
    message = task.json()

    # Publish the message to the "crawler_input_queue" queue
    channel.basic_publish(
        exchange="",  # Use the default exchange
        routing_key="crawler_input_queue",  # Route the message to the "crawler_input_queue" queue
        body=message,  # The message body is the JSON string
        properties=pika.BasicProperties(delivery_mode=2),  # Make the message persistent
    )

    # Print a confirmation message indicating that the task has been sent
    print(f"Crawl task sent: {task.tld}")

# Close the connection to the RabbitMQ server
connection.close()
