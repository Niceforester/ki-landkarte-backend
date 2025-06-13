# Backend für Mitteldeutsche KI-Landkarte

## Installation

- Python 3.12
- `pip install -r requirements.txt`

## Ausführen

- `docker compose up` (WIP, startet aktuell nur RabbitMQ)
- `fastapi dev app/main.py`

Das RabbitMQ Dashboard ist anschließend unter `http://localhost:15672/` mit den folgenden Credentials erreichbar:
- username: `guest`
- password: `guest`


## Entwicklung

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
