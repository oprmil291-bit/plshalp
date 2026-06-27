import httpx
import random
from loguru import logger
from src.config import settings
from src.services.mail_service import MailService
from src.services.captcha_solver import CaptchaSolver
from src.models.account import Account
from src.repositories.account_repository import AccountRepository
from src.database import async_session
from src.services.proxy_pool import proxy_pool
from src.utils.masking import get_random_user_agent

class Registrator:
    def __init__(self):
        self.mail = MailService()
        self.captcha = CaptchaSolver()

    async def register_new_account(self) -> bool:
        email, _ = await self.mail.get_temporary_email()
        password = f"P@ss{random.randint(100000, 999999)}x"
        proxy = await proxy_pool.get_proxy()
        
        try:
            token = await self.captcha.solve_recaptcha(
                site_key="6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXji8S5x",
                url=f"{settings.ARENA_BASE_URL}/register"
            )
            
            async with httpx.AsyncClient(proxies=proxy, timeout=settings.ARENA_API_TIMEOUT) as client:
                r = await client.post(
                    f"{settings.ARENA_BASE_URL}/api/v1/auth/register",
                    json={"email": email, "password": password, "captcha": token},
                    headers={"User-Agent": get_random_user_agent()}
                )
                if r.status_code in (200, 201):
                    arena_token = r.json().get("token")
                    async with async_session() as db:
                        repo = AccountRepository(db)
                        acc = Account(email=email, password=password, arena_token=arena_token, proxy=str(proxy))
                        await repo.save(acc)
                    logger.success(f"Зарегистрирован новый аккаунт Arena: {email}")
                    return True
        except Exception as e:
            logger.error(f"Ошибка при регистрации: {e}")
        return False
