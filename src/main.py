import asyncio
import sys
from loguru import logger
from src.database import init_db
from src.services.proxy_pool import proxy_pool
from src.bot import bot, dp
from src.worker import start_worker
from src.config import settings

logger.add("src/logs/app.log", rotation="20 MB", level=settings.LOG_LEVEL)

async def main():
    await init_db()
    if settings.USE_PROXIES:
        await proxy_pool.load_and_validate()

    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        await start_worker()
    else:
        logger.success("Запуск главного инстанса Telegram-бота")
        await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.warning("Бот остановлен принудительно.")
