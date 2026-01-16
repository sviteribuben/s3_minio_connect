# S3/MinIO Connect - Async S3 Client Demo Starter

Профессиональный демо-стартер пакет для работы с S3-совместимым хранилищем (MinIO, AWS S3) с использованием асинхронного Python и dependency injection.

## 🚀 Особенности

- ✅ **Асинхронный клиент** на основе `aiobotocore`
- ✅ **Dependency Injection** для гибкой конфигурации
- ✅ **Поддержка MinIO и AWS S3**
- ✅ **Типизация** с использованием type hints
- ✅ **Логирование** с настраиваемыми провайдерами
- ✅ **Docker Compose** для быстрого запуска MinIO
- ✅ **Валидация конфигурации**

## 📋 Требования

- Python 3.10+
- Docker и Docker Compose (для запуска MinIO)
- UV package manager (рекомендуется) или pip

## 🛠 Установка

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd s3_minio_connect
```

### 2. Установка зависимостей

С использованием UV (рекомендуется):

```bash
uv sync
```

Или с использованием pip:

```bash
pip install -e .
```

### 3. Настройка окружения

Скопируйте пример файла окружения:

```bash
cp .env.example .env
```

Отредактируйте `.env` файл с вашими настройками:

```env
S3_ENDPOINT_URL=http://localhost:9000
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin
S3_REGION=us-east-1
S3_BUCKET=test-bucket
S3_USE_SSL=false
```

## 🐳 Запуск MinIO с Docker Compose

### Запуск MinIO сервера

```bash
docker-compose up -d
```

Это запустит MinIO на:
- **API endpoint**: http://localhost:9000
- **Web Console**: http://localhost:8900

### Остановка MinIO

```bash
docker-compose down
```

### Просмотр логов

```bash
docker-compose logs -f minio
```

### Доступ к Web Console

Откройте браузер и перейдите на http://localhost:8900

**Учетные данные по умолчанию:**
- Username: `minioadmin`
- Password: `minioadmin`

> ⚠️ **Важно**: Для продакшена измените учетные данные в `docker-compose.yml` или используйте переменные окружения.

## 🎯 Использование

### Базовый пример

```python
import asyncio
from dotenv import load_dotenv
from di import DIContainer

async def main():
    load_dotenv()
    container = DIContainer()
    logger = container.get_logger()
    s3_client = container.create_s3_client()

    async with s3_client:
        # Загрузка файла
        await s3_client.upload_bytes(
            "my-file.txt",
            b"Hello, S3!",
            content_type="text/plain"
        )

        # Список объектов
        objects = await s3_client.list_objects(prefix="my-")
        print(f"Objects: {objects}")

        # Скачивание файла
        data = await s3_client.download_bytes("my-file.txt")
        print(f"Content: {data.decode()}")

        # Удаление файла
        await s3_client.delete_object("my-file.txt")

if __name__ == "__main__":
    asyncio.run(main())
```

### Запуск демо

```bash
python main.py
```

Или с UV:

```bash
uv run python main.py
```

## 📚 API Документация

### S3Client

Высокоуровневый асинхронный клиент для работы с S3-совместимым хранилищем.

#### Методы

##### `upload_bytes(key: str, data: bytes, content_type: str = "application/octet-stream")`

Загружает объект в S3 из байтов.

```python
await s3_client.upload_bytes(
    "path/to/file.txt",
    b"file content",
    content_type="text/plain"
)
```

##### `upload_fileobj(key: str, fileobj: BinaryIO, content_type: str = "application/octet-stream")`

Загружает объект в S3 из файлового объекта.

```python
with open("local-file.txt", "rb") as f:
    await s3_client.upload_fileobj("remote-file.txt", f)
```

##### `download_bytes(key: str) -> bytes`

Скачивает весь объект в память.

```python
data = await s3_client.download_bytes("path/to/file.txt")
```

##### `iter_object(key: str, chunk_size: int = 1024 * 1024) -> AsyncIterator[bytes]`

Итерирует по содержимому объекта частями (streaming).

```python
async for chunk in s3_client.iter_object("large-file.bin", chunk_size=8192):
    process_chunk(chunk)
```

##### `delete_object(key: str)`

Удаляет объект из бакета.

```python
await s3_client.delete_object("path/to/file.txt")
```

##### `list_objects(prefix: str = "") -> list[str]`

Возвращает список ключей объектов с заданным префиксом.

```python
objects = await s3_client.list_objects(prefix="documents/")
```

### Dependency Injection

#### DIContainer

Контейнер для управления зависимостями приложения.

```python
from di import DIContainer
from config import EnvironmentConfigProvider
from logging_config import StandardLoggerProvider

# Создание контейнера с кастомными провайдерами
config_provider = EnvironmentConfigProvider()
logger_provider = StandardLoggerProvider(level=logging.DEBUG)
container = DIContainer(
    config_provider=config_provider,
    logger_provider=logger_provider
)

# Получение зависимостей
config = container.get_config()
logger = container.get_logger()
s3_client = container.create_s3_client()
```

#### ConfigProvider

Интерфейс для провайдеров конфигурации.

```python
from config import ConfigProvider, S3Config

class CustomConfigProvider(ConfigProvider):
    def get_config(self) -> S3Config:
        return S3Config(
            endpoint_url="http://custom-endpoint:9000",
            access_key="custom-key",
            secret_key="custom-secret",
            bucket="custom-bucket"
        )
```

#### LoggerProvider

Интерфейс для провайдеров логгеров.

```python
from logging_config import LoggerProvider
import logging

class CustomLoggerProvider(LoggerProvider):
    def get_logger(self):
        logger = logging.getLogger("custom")
        # Настройка логгера
        return logger
```

## 🏗 Архитектура

```
s3_minio_connect/
├── config.py          # Конфигурация и провайдеры
├── di.py              # Dependency Injection контейнер
├── s3_client.py       # S3 клиент
├── logging_config.py  # Настройка логирования
├── main.py            # Точка входа
├── docker-compose.yml # MinIO сервер
└── .env.example       # Пример конфигурации
```

### Принципы проектирования

- **Dependency Injection**: Все зависимости инжектируются через контейнер
- **Интерфейсы**: Использование абстрактных классов для провайдеров
- **Неизменяемость**: Конфигурация использует `@dataclass(frozen=True)`
- **Валидация**: Автоматическая валидация конфигурации при создании

## 🔧 Настройка для AWS S3

Для использования с AWS S3 измените переменные окружения:

```env
S3_ENDPOINT_URL=https://s3.amazonaws.com
S3_ACCESS_KEY=your-aws-access-key
S3_SECRET_KEY=your-aws-secret-key
S3_REGION=us-west-2
S3_BUCKET=your-bucket-name
S3_USE_SSL=true
```

## 🧪 Разработка

### Установка dev зависимостей

```bash
uv sync --group dev
```

### Линтинг

```bash
ruff check .
```

### Форматирование

```bash
ruff format .
```

## 📝 Примеры использования

### Загрузка большого файла по частям

```python
async def upload_large_file(s3_client: S3Client, local_path: str, s3_key: str):
    with open(local_path, "rb") as f:
        await s3_client.upload_fileobj(s3_key, f, content_type="application/octet-stream")
```

### Скачивание и обработка большого файла

```python
async def process_large_file(s3_client: S3Client, s3_key: str):
    async for chunk in s3_client.iter_object(s3_key, chunk_size=1024 * 1024):
        # Обработка каждого чанка
        process_chunk(chunk)
```

### Массовая загрузка файлов

```python
async def upload_multiple_files(s3_client: S3Client, files: dict[str, bytes]):
    for key, data in files.items():
        await s3_client.upload_bytes(key, data)
        logger.info(f"Uploaded: {key}")
```

## 🐛 Решение проблем

### Ошибка подключения к Docker

Убедитесь, что Docker Desktop запущен:

```bash
docker ps
```

### Ошибка валидации конфигурации

Проверьте, что все обязательные переменные окружения установлены:

```bash
cat .env
```

### Ошибка доступа к бакету

Убедитесь, что:
1. MinIO запущен (`docker-compose ps`)
2. Учетные данные в `.env` совпадают с настройками MinIO
3. Бакет существует или будет создан автоматически

## 📄 Лицензия

MIT

## 🤝 Вклад

Приветствуются pull requests и issues!

## 📧 Контакты

Для вопросов и предложений создайте issue в репозитории.
