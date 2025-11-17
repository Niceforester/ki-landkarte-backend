import logging


def setup_logger() -> None:
    """Configures the global logging settings for the application.

    Sets the logging level to INFO and defines a consistent format
    for all log messages including timestamp, log level, logger name, and message.
    """
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )
