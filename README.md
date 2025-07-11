# Backend für Mitteldeutsche KI-Landkarte

## Ausführen

### Python (ohne Containerisierung)

Starten von MongoDB und RabbitMQ:
- `docker compose up -d`

Stoppen von MongoDB und RabbitMQ:
- `docker compose down -v`

Starten des Servers:
- `fastapi dev app/main.py`

Folgende Services sind anschließend erreichbar:
- RabbitMQ: `http://127.0.0.1:15672/`
  - Username: `guest`
  - Password: `guest`
- Backend: `http://127.0.0.1:8000/`

### Docker

Starten des Backends:
- `docker compose --file docker-compose-full.yml up -d --build`

Stoppen des Backends:
- `docker compose down -v`

Folgende Services sind anschließend erreichbar:
- RabbitMQ: `http://127.0.0.1:15672/`
  - Username: `guest`
  - Password: `guest`
- Backend: `http://127.0.0.1:8081/`

## Entwicklung

- Python 3.12
- Installieren der Dependencies:
  - `pip install -r requirements.txt`
- Empfohlene IDE: [PyCharm](https://www.jetbrains.com/pycharm/)
- Einrichtung der Git Hooks

```sh
git config --local core.hooksPath .githooks/
chmod +x .githooks/*
```

- Linter:
  - `ruff check .`
- Formatter:
  - `ruff format .`

## Hilfreiche Links

- [Python Dokumentation](https://docs.python.org/3.12/)
- [FastAPI Dokumentation](https://fastapi.tiangolo.com/)
