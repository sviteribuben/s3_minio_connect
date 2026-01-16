"""Main entry point for S3 client demonstration."""

import asyncio

from dotenv import load_dotenv

from di import DIContainer


async def main() -> None:
    """Run demonstration workflow for S3 client using dependency injection."""
    # Load environment variables from .env file
    load_dotenv()

    # Initialize dependency injection container
    container = DIContainer()

    # Get dependencies from container
    logger = container.get_logger()
    s3_client = container.create_s3_client()

    logger.info("Starting S3 demo")

    async with s3_client:
        key = "demo/hello.txt"
        data = b"Hello from aiobotocore + MinIO with dependency injection!\n"

        # Upload object
        await s3_client.upload_bytes(
            key, data, content_type="text/plain; charset=utf-8"
        )
        logger.info("Uploaded object: %s", key)

        # List objects
        keys = await s3_client.list_objects(prefix="demo/")
        logger.info("Objects in prefix 'demo/': %s", keys)

        # Download object
        downloaded = await s3_client.download_bytes(key)
        logger.info("Downloaded content: %s", downloaded.decode("utf-8").strip())

        # Stream object in chunks
        logger.debug("Streaming object in chunks:")
        async for chunk in s3_client.iter_object(key, chunk_size=8):
            logger.debug("Streamed chunk: %r", chunk)

        # Delete object
        await s3_client.delete_object(key)
        logger.info("Deleted object: %s", key)

    logger.info("Demo finished successfully")


if __name__ == "__main__":
    asyncio.run(main())
