import logging
from logging import Logger


def configure_logging(level: int = logging.INFO) -> Logger:
    """Configure and return application logger.

    Parameters
    ----------
    level : int, optional
        Logging level from :mod:`logging`, by default logging.INFO.

    Returns
    -------
    logging.Logger
        Configured root application logger.
    """
    logger = logging.getLogger("s3_demo")
    logger.setLevel(level)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger
