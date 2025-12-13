# Video Analytics Telegram Bot

Тестовое задание: Telegram-бот для аналитики по видео-креаторам на основе естественного языка.

## Стек

* Python 3.12+ (Docker образ использует `python:3.12-slim`)
* PostgreSQL 16
* Telegram bot: `aiogram`
* LLM: Cerebras (Chat Completions API)
* ORM/доступ к БД: `SQLAlchemy 2.x` (async) + `asyncpg`

## Как это работает

1. Бот принимает текстовое сообщение от пользователя.
2. Отправляет запрос в LLM.
3. LLM возвращает JSON со структурой запроса (`QuerySpec`).
4. По `QuerySpec` собирается SQL-запрос.
5. Запрос выполняется в PostgreSQL.
6. Пользователю возвращается одно числовое значение.

## Переменные окружения

Скопируйте пример и заполните `.env`:

```bash
cp .env.example .env
```

### Обязательные переменные

* `TELEGRAM_BOT_TOKEN` — токен Telegram-бота
* `CEREBRAS_API_KEY` — API-ключ Cerebras
* `POSTGRES_DB` — имя базы данных
* `POSTGRES_USER` — пользователь БД
* `POSTGRES_PASSWORD` — пароль пользователя БД

### Опциональные переменные

* `CEREBRAS_MODEL` — модель LLM (например, `llama-3.3-70b`)
* `CEREBRAS_BASE_URL` — базовый URL Cerebras API
  Рекомендуемое значение:

  ```
  https://api.cerebras.ai/v1
  ```

### DATABASE_URL

При запуске **в Docker Compose** важно использовать hostname сервиса базы данных (`postgres`), а не `localhost`.

Пример корректного значения:

```env
DATABASE_URL=postgresql+asyncpg://analytics:analytics@postgres:5432/analytics
```

## Запуск проекта (Docker Compose)

Сборка и запуск всех сервисов:

```bash
docker compose up -d --build
```

### Сервисы

* `postgres` — PostgreSQL
* `migrate` — применение SQL-миграций (инициализация схемы)
* `load_json` — загрузка исходных данных (`videos.json`) в БД
* `bot` — Telegram-бот

### Логи

```bash
docker compose logs -f bot
docker compose logs -f migrate
docker compose logs -f load_json
```

### Остановка

```bash
docker compose down
```

Полная очистка данных (включая volume БД):

```bash
docker compose down -v
```

## Примеры запросов

* «Сколько всего видео есть в системе?»
* «Сколько видео у креатора с id cd87be38b50b4fdd8342bb3c383f3c7d вышло с 1 ноября 2025 по 5 ноября 2025 включительно?»
* «Сколько видео набрало больше 100 000 просмотров за всё время?»
* «На сколько просмотров в сумме выросли все видео 28 ноября 2025?»
* «Сколько разных видео получали новые просмотры 27 ноября 2025?»
