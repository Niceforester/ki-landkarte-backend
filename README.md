# Backend für Mitteldeutsche KI-Landkarte

  ## Ausführen

Start:
- `docker compose up --build`

Stop:
- `docker compose down`

Die API ist anschließend unter `http://127.0.0.1:8081/` erreichbar.

Das RabbitMQ Dashboard ist anschließend unter `http://127.0.0.1:15672/` mit den folgenden Credentials erreichbar:
- username: `guest`
- password: `guest`


## Entwicklung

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
