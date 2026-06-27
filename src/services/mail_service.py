import httpx
from loguru import logger
from src.config import settings

class MailService:
    async def get_temporary_email(self) -> tuple[str, str]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                if settings.MAIL_PROVIDER == "1secmail":
                    r = await client.get("https://www.1secmail.com/api/v1/?action=genRandomMailbox&count=1")
                    email = r.json()[0]
                    return email, email.split("@")[0]
                raise ValueError("Unsupported provider")
        except Exception as e:
            logger.error(f"Mail error: {e}")
            raise e
