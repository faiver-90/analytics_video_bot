# Video Analytics Telegram Bot

Тестовое задание: Telegram-бот для аналитики по видео-креаторам на основе естественного языка.

## Стек

- Python 3.11+
- PostgreSQL
- Telegram bot: `aiogram`
- LLM: Cerebras
- ORM/доступ к БД: `SQLAlchemy 2.x` (async) + `asyncpg`
- @AnalyticsVideoBot - `адрес бота`

## Структура проекта

```text
analytics_bot/
├─ pyproject.toml
├─ README.md
├─ app/
│  ├─ __init__.py
│  ├─ config.py           # настройки (токены, DSN БД)
│  ├─ db.py               # создание async engine и сессий
│  ├─ dsl.py              # мини-DSL (QuerySpec) и сборка SQL
│  ├─ llm.py              # вызов LLM и превращение текста запроса в QuerySpec
│  ├─ queries.py          # выполнение QuerySpec против БД
│  ├─ bot.py              # Telegram-бот (aiogram)
│  └─ loader.py           # загрузка JSON в БД
└─ migrations/
   └─ 001_init.sql        # схема БД (videos + video_snapshots)
```

## Подготовка окружения

1. Установка зависимостей:

```bash
pip install .
```

или (разработка):

```bash
pip install -e .
```

2. Настроить переменные окружения (например, через `.env` в корне):

```env
TELEGRAM_BOT_TOKEN=
DATABASE_URL=

CEREBRAS_API_KEY=
CEREBRAS_MODEL=
CEREBRAS_BASE_URL=
```

## Создание БД и таблиц

1. Создать БД в PostgreSQL:

```bash
createdb video_analytics
```

2. Применить миграцию:

```bash
psql -d video_analytics -f migrations/001_init.sql
```

## Загрузка JSON-данных

Файл `videos.json` должен содержать массив объектов `videos` с вложенным массивом почасовых снапшотов.

```bash
 python -m app.json_parser.json_loader --json-path ./videos.json
 ```

Скрипт:

- парсит JSON-массив `videos`;
- вставляет данные в таблицу `videos`;
- вставляет почасовые снапшоты в `video_snapshots`.

## Запуск бота

```bash
python -m app.bot
```

Бот:

- принимает текстовые сообщения;
- отправляет их в LLM;
- LLM возвращает JSON со структурой запроса (`QuerySpec`);
- по `QuerySpec` собирается SQL и выполняется запрос;
- пользователю возвращается одно число.

## Слой "естественный язык → формальный запрос"

См. `app/dsl.py` и `app/llm.py`.

### DSL (QuerySpec)

Pydantic-модель:

- `target`: `"videos"` или `"snapshots"` (какая таблица)
- `metric`: `"count" | "sum" | "count_distinct"`
- `field`: поле для метрики
- `filters`: список фильтров с полями:
  - `field`: имя поля
  - `op`: оператор (`eq`, `gt`, `gte`, `lt`, `lte`, `between`)
  - `value`: значение
  - `value_to`: верхняя граница для `between` (или `null`)

### LLM-интерпретация

В `app/llm.py`:

- Собирается system-подсказка с описанием таблиц `videos` и `video_snapshots` и правилами выбора:
  - какую таблицу использовать (итоговые метрики → `videos`, динамика/прирост → `snapshots`);
  - какую метрику (`count`, `sum`, `count_distinct`);
  - какие фильтры и по каким полям.

### Выполнение запросов

В `app/queries.py`:

- `build_sql(QuerySpec)` генерирует SQL с плейсхолдерами `%(:name)s`.
- SQL выполняется через async SQLAlchemy и возвращается скалярное значение.
- Бот возвращает это значение как строку пользователю.

## Примеры запросов

- «Сколько всего видео есть в системе?»
- «Сколько видео у креатора с id 123 вышло с 1 ноября 2025 по 5 ноября 2025 включительно?»
- «Сколько видео набрало больше 100 000 просмотров за всё время?»
- «На сколько просмотров в сумме выросли все видео 28 ноября 2025?»
- «Сколько разных видео получали новые просмотры 27 ноября 2025?»

## Где править под своё тестовое

- Описание схемы и правил — `app/llm.py` (system-промпт и примеры).
- SQL/QuerySpec → SQL — `app/dsl.py`, `app/queries.py`.
- Telegram-логика и обработка ошибок — `app/bot.py`.
- 
#   a n a l y t i c s _ v i d e o _ b o t 
 
 