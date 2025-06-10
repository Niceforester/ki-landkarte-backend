import os
import pika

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

# List of queues to be created
queues = [
    "crawler_input_queue",
    "crawler_result_queue",
    "extractor_result_queue",
    "updater_output_queue",
]

# Declare each queue as durable (survives server restarts)
for queue in queues:
    channel.queue_declare(queue=queue, durable=True)

# Print confirmation message
print("Queues wurden erstellt.")

# Close the connection to the RabbitMQ server
connection.close()
