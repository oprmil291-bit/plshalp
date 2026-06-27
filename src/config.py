from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    ENVIRONMENT: str = "production"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_ADMIN_IDS: List[int]

    DATABASE_URL: str = "sqlite+aiosqlite:///./src/data/arena_bot.db"

    CAPTCHA_PROVIDER: str = "2captcha"
    CAPTCHA_API_KEY: str = "your_key"
    MAIL_PROVIDER: str = "1secmail"

    ARENA_BASE_URL: str = "https://api.arena.ai"
    ARENA_API_TIMEOUT: int = 45

    USE_PROXIES: bool = True
    PROXY_TYPE: str = "socks5"
    PROXY_FILE: str = "proxies.txt"
    PROXY_CHECK_URL: str = "https://httpbin.org/ip"
    PROXY_CHECK_TIMEOUT: int = 8
    PROXY_MAX_FAILS: int = 3

    YOOKASSA_SHOP_ID: str = "shop_id"
    YOOKASSA_SECRET_KEY: str = "secret"
    YOOKASSA_RETURN_URL: str = "https://t.me/yourbot"

    FREE_DAILY_LIMIT: int = 10
    PREMIUM_DAILY_LIMIT: int = 1000
    SUBSCRIPTION_PRICE: float = 299.00

    REGISTRATION_DELAY_MIN: float = 30.0
    REGISTRATION_DELAY_MAX: float = 60.0
    WORKER_INTERVAL_SECONDS: int = 25

settings = Settings()
