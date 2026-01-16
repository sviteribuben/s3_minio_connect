"""Configuration interfaces and implementations for S3 client."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class S3Config:
    """Immutable configuration for S3-compatible object storage.

    Parameters
    ----------
    endpoint_url : str
        S3 endpoint URL (for example, MinIO endpoint).
    access_key : str
        Access key for S3-compatible storage.
    secret_key : str
        Secret key for S3-compatible storage.
    region_name : str, optional
        AWS region name, by default ``"us-east-1"``.
    bucket : str, optional
        Default bucket name, by default ``"test-bucket"``.
    use_ssl : bool, optional
        Whether to use SSL for the endpoint, by default ``False``.
    """

    endpoint_url: str
    access_key: str
    secret_key: str
    region_name: str = "us-east-1"
    bucket: str = "test-bucket"
    use_ssl: bool = False

    def __post_init__(self) -> None:
        """Validate configuration after initialization."""
        if not self.endpoint_url:
            raise ValueError("endpoint_url is required")
        if not self.access_key:
            raise ValueError("access_key is required")
        if not self.secret_key:
            raise ValueError("secret_key is required")
        if not self.bucket:
            raise ValueError("bucket is required")


class ConfigProvider(ABC):
    """Abstract interface for configuration providers."""

    @abstractmethod
    def get_config(self) -> S3Config:
        """Get S3 configuration.

        Returns
        -------
        S3Config
            Configuration instance.

        Raises
        ------
        ValueError
            If required configuration values are missing.
        """
        pass


class EnvironmentConfigProvider(ConfigProvider):
    """Configuration provider that reads from environment variables."""

    def __init__(
        self,
        endpoint_url: Optional[str] = None,
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        region_name: Optional[str] = None,
        bucket: Optional[str] = None,
        use_ssl: Optional[bool] = None,
    ) -> None:
        """Initialize provider with optional overrides.

        Parameters
        ----------
        endpoint_url : str, optional
            Override for S3_ENDPOINT_URL environment variable.
        access_key : str, optional
            Override for S3_ACCESS_KEY environment variable.
        secret_key : str, optional
            Override for S3_SECRET_KEY environment variable.
        region_name : str, optional
            Override for S3_REGION environment variable.
        bucket : str, optional
            Override for S3_BUCKET environment variable.
        use_ssl : bool, optional
            Override for S3_USE_SSL environment variable.
        """
        import os

        self._endpoint_url = endpoint_url or os.getenv("S3_ENDPOINT_URL")
        self._access_key = access_key or os.getenv("S3_ACCESS_KEY")
        self._secret_key = secret_key or os.getenv("S3_SECRET_KEY")
        self._region_name = region_name or os.getenv("S3_REGION", "us-east-1")
        self._bucket = bucket or os.getenv("S3_BUCKET", "test-bucket")
        self._use_ssl = (
            use_ssl
            if use_ssl is not None
            else os.getenv("S3_USE_SSL", "false").lower() == "true"
        )

    def get_config(self) -> S3Config:
        """Get S3 configuration from environment variables.

        Returns
        -------
        S3Config
            Configuration instance.

        Raises
        ------
        ValueError
            If required environment variables are missing.
        """
        return S3Config(
            endpoint_url=self._endpoint_url or "",
            access_key=self._access_key or "",
            secret_key=self._secret_key or "",
            region_name=self._region_name or "us-east-1",
            bucket=self._bucket or "test-bucket",
            use_ssl=self._use_ssl,
        )
