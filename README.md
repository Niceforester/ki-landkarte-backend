# Backend für Mitteldeutsche KI-Landkarte

## Ausführen

### Entwicklung

```shell
# Installieren der Dependencies
$ pip install -r requirements.txt
# Starten von MongoDB und RabbitMQ
$ docker compose --file docker-compose-dev.yml up -d
# Starten des UAS
$ fastapi dev app/main_user.py --port 8000
# Starten des DAS
$ fastapi dev app/main_data.py --port 8001  

# Beenden von MongoDB und RabbitMQ
$ docker compose down -v
```

Folgende Services sind anschließend erreichbar:
- RabbitMQ: `http://127.0.0.1:15672/`
  - Username: `guest`
  - Password: `guest`
- Backend (UAS): `http://127.0.0.1:8000/`
- Backend (DAS): `http://127.0.0.1:8001/`
- MongoDB:
  - kann über `docker` eingesehen werden, siehe dafür [Testdaten in MongoDB](#testdaten-in-mongodb)

### Docker

```shell
# Starten des Backends
$ docker compose up -d --build

# Stoppen des Backends
$ docker compose down -v
```

Folgende Services sind anschließend erreichbar:
- RabbitMQ: `http://127.0.0.1:15672/`
  - Username: `guest`
  - Password: `guest`
- Backend (UAS): `http://127.0.0.1:8000/`
- Backend (DAS): `http://127.0.0.1:8001/`
- MongoDB:
  - kann über `docker` eingesehen werden, siehe dafür [Testdaten in MongoDB](#testdaten-in-mongodb)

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

### Testdaten in MongoDB

Optional: Einfügen der Mock-Daten:

```shell
# Datei mit Mock-Daten in den Container kopieren
$ docker cp scripts/insert_data_into_db.js mongodb:insert.js
# Datei mit Mock-Daten im Container ausführen
$ docker exec -it mongodb mongo -u root -p example --authenticationDatabase admin /insert.js
```
Um den Inhalt der Collections zu sehen, können folgende Befehle genutzt werden:

```shell
# als Admin im MongoDB Container verifizieren
$ docker exec -it mongodb mongo -u root -p example --authenticationDatabase admin
# zur DB wechseln
> use mydb
switched to db mydb
# vorhandene Collections anzeigen
> show collections
CompanyDBModel
CompanyOverviewDBModel
ExtractorDBResult
CrawlResultDBModel
# alle Elemente einzelner Collections ausgeben
> db.CompanyDBModel.find()
# ...
> db.CompanyOverviewDBModel.find()
# ...
> db.ExtractorDBResult.find()
# ...
> db.CrawlResultDBModel.find()
# ...
```

## Hilfreiche Links

- [Python Dokumentation](https://docs.python.org/3.12/)
- [FastAPI Dokumentation](https://fastapi.tiangolo.com/)
