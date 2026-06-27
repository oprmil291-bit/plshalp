import asyncio
from loguru import logger
from src.config import settings
from src.services.registrator import Registrator
from src.utils.masking import get_random_delay

async def start_worker():
    logger.info("Воркер фоновой регистрации аккаунтов Arena запущен")
    registrator = Registrator()
    while True:
        try:
            logger.info("Запуск фоновой проверки и авторегистрации нового аккаунта...")
            await registrator.register_new_account()
            sleep_time = get_random_delay(settings.REGISTRATION_DELAY_MIN, settings.REGISTRATION_DELAY_MAX)
            logger.info(f"Воркер засыпает на {sleep_time:.1f} сек.")
            await asyncio.sleep(sleep_time)
        except Exception as e:
            logger.error(f"Ошибка в цикле авторегистрации воркера: {e}")
            await asyncio.sleep(60)
