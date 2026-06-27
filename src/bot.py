from aiogram import Bot, Dispatcher
from src.config import settings
from src.handlers.main import router as main_router
from src.handlers.text import text_router
from src.handlers.image import image_router
from src.handlers.code import code_router
from src.handlers.web import web_router
from src.handlers.payment import payment_router
from src.handlers.referral import referral_router
from src.handlers.admin import admin_router
from src.middlewares.limit_middleware import LimitMiddleware

bot = Bot(token=settings.TELEGRAM_BOT_TOKEN, parse_mode="HTML")
dp = Dispatcher()

# Подключаем проверку лимитов
text_router.message.middleware(LimitMiddleware())
image_router.message.middleware(LimitMiddleware())
code_router.message.middleware(LimitMiddleware())
web_router.message.middleware(LimitMiddleware())

# Регистрируем все роутеры
dp.include_router(main_router)
dp.include_router(text_router)
dp.include_router(image_router)
dp.include_router(code_router)
dp.include_router(web_router)
dp.include_router(payment_router)
dp.include_router(referral_router)
dp.include_router(admin_router)
