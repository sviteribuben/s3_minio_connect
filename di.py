"""Dependency injection container for S3 client application."""

from typing import Optional

from config import ConfigProvider, EnvironmentConfigProvider, S3Config
from logging_config import LoggerProvider, StandardLoggerProvider
from s3_client import S3Client


class DIContainer:
    """Simple dependency injection container.

    Manages lifecycle and dependencies for the application components.
    """

    def __init__(
        self,
        config_provider: Optional[ConfigProvider] = None,
        logger_provider: Optional[LoggerProvider] = None,
    ) -> None:
        """Initialize DI container with optional providers.

        Parameters
        ----------
        config_provider : ConfigProvider, optional
            Configuration provider. If None, uses EnvironmentConfigProvider.
        logger_provider : LoggerProvider, optional
            Logger provider. If None, uses StandardLoggerProvider.
        """
        self._config_provider = config_provider or EnvironmentConfigProvider()
        self._logger_provider = logger_provider or StandardLoggerProvider()
        self._config: Optional[S3Config] = None
        self._logger = None

    def get_config(self) -> S3Config:
        """Get S3 configuration (singleton).

        Returns
        -------
        S3Config
            Configuration instance.
        """
        if self._config is None:
            self._config = self._config_provider.get_config()
        return self._config

    def get_logger(self):
        """Get application logger (singleton).

        Returns
        -------
        logging.Logger
            Configured logger instance.
        """
        if self._logger is None:
            self._logger = self._logger_provider.get_logger()
        return self._logger

    def create_s3_client(self) -> S3Client:
        """Create a new S3 client instance.

        Returns
        -------
        S3Client
            New S3 client instance configured with container's config.
        """
        config = self.get_config()
        return S3Client(config)
