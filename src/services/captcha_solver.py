import httpx
import asyncio
from tenacity import retry, stop_after_attempt, wait_fixed
from src.config import settings

class CaptchaSolver:
    @retry(stop=stop_after_attempt(5), wait=wait_fixed(10))
    async def solve_recaptcha(self, site_key: str, url: str) -> str:
        if settings.CAPTCHA_PROVIDER != "2captcha":
            raise NotImplementedError()

        async with httpx.AsyncClient() as client:
            res = await client.post(
                "http://2captcha.com/in.php",
                data={
                    "key": settings.CAPTCHA_API_KEY,
                    "method": "userrecaptcha",
                    "googlekey": site_key,
                    "pageurl": url,
                    "json": 1
                }
            )
            task_id = res.json().get("request")
            for _ in range(30):
                await asyncio.sleep(5)
                check = await client.get(
                    f"http://2captcha.com/res.php?key={settings.CAPTCHA_API_KEY}&action=get&id={task_id}&json=1"
                )
                data = check.json()
                if data.get("status") == 1:
                    return data.get("request")
            raise Exception("Captcha Timeout")
