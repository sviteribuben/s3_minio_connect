"""Logging configuration with dependency injection support."""

import logging
from abc import ABC, abstractmethod
from logging import Logger
from typing import Optional


class LoggerProvider(ABC):
    """Abstract interface for logger providers."""

    @abstractmethod
    def get_logger(self) -> Logger:
        """Get configured logger instance.

        Returns
        -------
        logging.Logger
            Configured logger instance.
        """
        pass


class StandardLoggerProvider(LoggerProvider):
    """Standard logger provider with console output."""

    def __init__(
        self,
        name: str = "s3_demo",
        level: int = logging.INFO,
        format_string: Optional[str] = None,
        date_format: Optional[str] = None,
    ) -> None:
        """Initialize logger provider.

        Parameters
        ----------
        name : str, optional
            Logger name, by default "s3_demo".
        level : int, optional
            Logging level, by default logging.INFO.
        format_string : str, optional
            Custom format string. If None, uses default.
        date_format : str, optional
            Custom date format. If None, uses default.
        """
        self._name = name
        self._level = level
        self._format_string = format_string or "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
        self._date_format = date_format or "%Y-%m-%d %H:%M:%S"
        self._logger: Optional[Logger] = None

    def get_logger(self) -> Logger:
        """Get or create configured logger instance.

        Returns
        -------
        logging.Logger
            Configured logger instance.
        """
        if self._logger is None:
            self._logger = logging.getLogger(self._name)
            self._logger.setLevel(self._level)
            self._logger.propagate = False

            if not self._logger.handlers:
                handler = logging.StreamHandler()
                formatter = logging.Formatter(
                    fmt=self._format_string,
                    datefmt=self._date_format,
                )
                handler.setFormatter(formatter)
                self._logger.addHandler(handler)

        return self._logger


def configure_logging(level: int = logging.INFO) -> Logger:
    """Configure and return application logger (legacy function for backward compatibility).

    Parameters
    ----------
    level : int, optional
        Logging level from :mod:`logging`, by default logging.INFO.

    Returns
    -------
    logging.Logger
        Configured root application logger.
    """
    provider = StandardLoggerProvider(level=level)
    return provider.get_logger()
