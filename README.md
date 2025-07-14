# Backend für Mitteldeutsche KI-Landkarte

## Ausführen

### Entwicklung

```shell
# Installieren der Dependencies
$ pip install -r requirements.txt
# Starten von MongoDB und RabbitMQ
$ docker compose up -d
# Starten des Servers
$ fastapi dev app/main.py

# Beenden von MongoDB und RabbitMQ
$ docker compose down -v
```

Folgende Services sind anschließend erreichbar:
- RabbitMQ: `http://127.0.0.1:15672/`
  - Username: `guest`
  - Password: `guest`
- Backend: `http://127.0.0.1:8000/`

### Docker

```shell
# Starten des Backends
$ docker compose --file docker-compose-full.yml up -d --build

# Stoppen des Backends
$ docker compose down -v
```

Folgende Services sind anschließend erreichbar:
- RabbitMQ: `http://127.0.0.1:15672/`
  - Username: `guest`
  - Password: `guest`
- Backend: `http://127.0.0.1:8081/`

## Entwicklungsumgebung

- Python 3.12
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
