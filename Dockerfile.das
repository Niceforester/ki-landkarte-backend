FROM python:3.12

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV MONGO_HOST=mongodb
ENV RABBITMQ_HOST=rabbitmq

EXPOSE 8001

ENTRYPOINT ["fastapi", "run", "app/main_das.py", "--port", "8001"]
