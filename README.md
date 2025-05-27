# Backend für Mitteldeutsche KI-Landkarte

## Entwicklungsumgebung

Für die Entwicklung mit Kotlin empfehlen wir IntelliJ IDEA.
Für Informationen wie ihr euch IntelliJ IDEA einrichtet, folgt dieser [Anleitung](https://gitlab.dit.htwk-leipzig.de/ki-landkarte/playground/-/tree/main/backend?ref_type=heads#development-environment).

## Bauen und Ausführen

Der Server kann über IntelliJ IDEA gestartet werden.

Weitere praktische Befehle sind:

| Task                                    | Description                                                          |
|-----------------------------------------|----------------------------------------------------------------------|
| `./gradlew test`                        | Run the tests                                                        |
| `./gradlew build`                       | Build everything                                                     |
| `./gradlew buildFatJar`                 | Build an executable JAR of the server with all dependencies included |
| `./gradlew buildImage`                  | Build the docker image to use with the fat JAR                       |
| `./gradlew publishImageToLocalRegistry` | Publish the docker image locally                                     |
| `./gradlew run`                         | Run the server                                                       |
| `./gradlew runDocker`                   | Run using the local docker image                                     |

Falls der Server bei euch erfolgreich gestartet ist, solltet ihr diese Nachricht sehen:

```
2024-12-04 14:32:45.584 [main] INFO  Application - Application started in 0.303 seconds.
2024-12-04 14:32:45.682 [main] INFO  Application - Responding at http://0.0.0.0:8080
```

Über den Link ist der Server dann erreichbar.

## Hilfreiche Links

- [Kotlin Dokumentation](https://kotlinlang.org/docs/home.html)
- [Ktor Dokumentation](https://ktor.io/docs/home.html)
