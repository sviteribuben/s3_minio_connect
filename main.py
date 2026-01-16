import asyncio

from dotenv import load_dotenv

from logging_config import configure_logging
from s3_client import S3Client, load_config_from_env


async def main() -> None:
    """Run demonstration workflow for S3 client."""
    load_dotenv()
    logger = configure_logging()

    config = load_config_from_env()
    logger.info("Starting S3 demo")

    async with S3Client(config) as s3:
        key = "demo/hello.txt"
        data = b"Hello from aiobotocore + MinIO with logging!\n"

        await s3.upload_bytes(key, data, content_type="text/plain; charset=utf-8")

        keys = await s3.list_objects(prefix="demo/")
        logger.info("Objects in prefix 'demo/': %s", keys)

        downloaded = await s3.download_bytes(key)
        logger.info("Downloaded content: %s", downloaded.decode("utf-8").strip())

        async for chunk in s3.iter_object(key, chunk_size=8):
            logger.debug("Streamed chunk: %r", chunk)

        await s3.delete_object(key)
        logger.info("Demo finished")


if __name__ == "__main__":
    asyncio.run(main())
