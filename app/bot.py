import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.configs.config import settings
from app.db.db import get_session
from app.db.queries import execute_query
from app.llm.llm import interpret_query

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


async def handle_start(message: Message) -> None:
    await message.answer(
        """Привет! Я бот для аналитики по видео.
"
        "Задай вопрос на русском, например:
"
        "— Сколько всего видео есть в системе?
"
        "— На сколько просмотров в сумме выросли все видео 28 ноября 2025?"
    """
    )


async def handle_text(message: Message) -> None:
    user_text = message.text or ""
    logger.info(
        "New query from %s: %s",
        message.from_user.id if message.from_user else "unknown",
        user_text,
    )

    # 1. Интерпретируем запрос через DeepSeek → QuerySpec
    try:
        spec = interpret_query(user_text)
    except Exception as exc:  # noqa: BLE001
        logger.exception("interpret_query failed: %s", exc)
        await message.answer(
            "Не удалось интерпретировать запрос. Попробуйте переформулировать вопрос."
        )
        return

    # 2. Выполняем запрос к БД
    try:
        async with get_session() as session:
            value = await execute_query(spec, session)
    except Exception as exc:  # noqa: BLE001
        logger.exception("execute_query failed: %s", exc)
        await message.answer("Ошибка при выполнении запроса к базе данных.")
        return

    # 3. Отвечаем пользователю одним числом
    await message.answer(str(value))


async def main() -> None:
    bot = Bot(token=settings.telegram_bot_token)
    dp = Dispatcher()

    dp.message.register(handle_start, CommandStart())
    dp.message.register(handle_text, F.text)

    logger.info("Bot started...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
