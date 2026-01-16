import logging
import os
from contextlib import AsyncExitStack
from typing import AsyncIterator, BinaryIO, Optional

from aiobotocore.session import AioSession


logger = logging.getLogger("s3_demo.s3")


class S3Config:
    """Configuration for S3-compatible object storage.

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

    def __init__(
        self,
        endpoint_url: str,
        access_key: str,
        secret_key: str,
        region_name: str = "us-east-1",
        bucket: str = "test-bucket",
        use_ssl: bool = False,
    ) -> None:
        self.endpoint_url = endpoint_url
        self.access_key = access_key
        self.secret_key = secret_key
        self.region_name = region_name
        self.bucket = bucket
        self.use_ssl = use_ssl


class S3Client:
    """High-level asynchronous client for S3-compatible storage.

    The client manages an :class:`aiobotocore.session.AioSession` and reuses a
    single S3 client instance for the application lifetime to reduce
    connection overhead.

    Parameters
    ----------
    config : S3Config
        Configuration for the S3 client.
    """

    def __init__(self, config: S3Config) -> None:
        self._config = config
        self._session: Optional[AioSession] = None
        self._exit_stack: Optional[AsyncExitStack] = None
        self._s3_client = None

    async def __aenter__(self) -> "S3Client":
        await self._init()
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        await self.aclose()

    async def _init(self) -> None:
        """Initialize session and internal S3 client if needed"""
        if self._session is not None:
            return

        logger.info(
            "Initializing S3 client (endpoint=%s, bucket=%s)",
            self._config.endpoint_url,
            self._config.bucket,
        )
        self._session = AioSession()
        self._exit_stack = AsyncExitStack()
        await self._exit_stack.__aenter__()

        self._s3_client = await self._exit_stack.enter_async_context(
            self._session.create_client(
                "s3",
                region_name=self._config.region_name,
                endpoint_url=self._config.endpoint_url,
                aws_access_key_id=self._config.access_key,
                aws_secret_access_key=self._config.secret_key,
                use_ssl=self._config.use_ssl,
            )
        )

        await self._ensure_bucket()

    async def aclose(self) -> None:
        """Close the underlying S3 client and session"""
        if self._exit_stack is not None:
            logger.info("Closing S3 client")
            await self._exit_stack.aclose()

        self._exit_stack = None
        self._session = None
        self._s3_client = None

    @property
    def bucket(self) -> str:
        return self._config.bucket

    async def _ensure_bucket(self) -> None:
        """Create bucket if it does not exist.

        Notes
        -----
        The operation is idempotent and safe to call multiple times.
        """
        assert self._s3_client is not None

        logger.debug("Ensuring bucket exists: %s", self.bucket)
        resp = await self._s3_client.list_buckets()
        existing = {b["Name"] for b in resp.get("Buckets", [])}
        if self.bucket not in existing:
            logger.info("Bucket %s not found, creating", self.bucket)
            await self._s3_client.create_bucket(Bucket=self.bucket)
        else:
            logger.debug("Bucket %s already exists", self.bucket)

    async def upload_bytes(
        self,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
    ) -> None:
        """Upload an object to S3 from bytes.

        Parameters
        ----------
        key : str
            Object key inside the bucket.
        data : bytes
            Raw bytes to upload.
        content_type : str, optional
            MIME content type, by default ``"application/octet-stream"``.
        """
        assert self._s3_client is not None

        logger.info("Uploading object to %s/%s (size=%d)", self.bucket, key, len(data))
        await self._s3_client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
        )

    async def upload_fileobj(
        self,
        key: str,
        fileobj: BinaryIO,
        content_type: str = "application/octet-stream",
    ) -> None:
        """Upload an object to S3 from a file-like object.

        Parameters
        ----------
        key : str
            Object key inside the bucket.
        fileobj : BinaryIO
            File-like object opened in binary mode.
        content_type : str, optional
            MIME content type, by default ``"application/octet-stream"``.
        """
        assert self._s3_client is not None

        logger.info("Uploading file object to %s/%s", self.bucket, key)
        await self._s3_client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=fileobj,
            ContentType=content_type,
        )

    async def download_bytes(self, key: str) -> bytes:
        """Download entire object content into memory.

        Parameters
        ----------
        key : str
            Object key inside the bucket.

        Returns
        -------
        bytes
            Object content as bytes.
        """
        assert self._s3_client is not None

        logger.info("Downloading object %s/%s", self.bucket, key)
        resp = await self._s3_client.get_object(Bucket=self.bucket, Key=key)
        async with resp["Body"] as stream:
            data = await stream.read()
        logger.debug("Downloaded %d bytes from %s/%s", len(data), self.bucket, key)
        return data

    async def iter_object(
        self,
        key: str,
        chunk_size: int = 1024 * 1024,
    ) -> AsyncIterator[bytes]:
        """Iterate over object content in chunks.

        Parameters
        ----------
        key : str
            Object key inside the bucket.
        chunk_size : int, optional
            Maximum chunk size in bytes, by default ``1024 * 1024``.

        Yields
        ------
        bytes
            Next chunk of object data.
        """
        assert self._s3_client is not None

        logger.info(
            "Streaming object %s/%s in chunks (chunk_size=%d)",
            self.bucket,
            key,
            chunk_size,
        )
        resp = await self._s3_client.get_object(Bucket=self.bucket, Key=key)
        body = resp["Body"]
        async with body:
            while True:
                chunk = await body.read(chunk_size)
                if not chunk:
                    break
                yield chunk

    async def delete_object(self, key: str) -> None:
        """Delete object from bucket.

        Parameters
        ----------
        key : str
            Object key inside the bucket.
        """
        assert self._s3_client is not None

        logger.info("Deleting object %s/%s", self.bucket, key)
        await self._s3_client.delete_object(Bucket=self.bucket, Key=key)

    async def list_objects(self, prefix: str = "") -> list[str]:
        """List object keys in the bucket with a given prefix.

        Parameters
        ----------
        prefix : str, optional
            Key prefix filter, by default empty string.

        Returns
        -------
        list of str
            Sorted list of object keys matching the prefix.
        """
        assert self._s3_client is not None

        logger.info("Listing objects in %s with prefix=%r", self.bucket, prefix)
        paginator = self._s3_client.get_paginator("list_objects_v2")
        keys: list[str] = []

        async for page in paginator.paginate(Bucket=self.bucket, Prefix=prefix):
            for item in page.get("Contents", []):
                keys.append(item["Key"])

        keys.sort()
        logger.debug("Found %d objects in %s", len(keys), self.bucket)
        return keys


def load_config_from_env() -> S3Config:
    """Load S3 configuration from environment variables.

    Returns
    -------
    S3Config
        Configuration built from environment variables.
    """
    return S3Config(
        endpoint_url=os.getenv("S3_ENDPOINT_URL", "http://localhost:9000"),
        access_key=os.getenv("S3_ACCESS_KEY", "minio"),
        secret_key=os.getenv("S3_SECRET_KEY", "minio123"),
        region_name=os.getenv("S3_REGION", "us-east-1"),
        bucket=os.getenv("S3_BUCKET", "test-bucket"),
        use_ssl=False,
    )
