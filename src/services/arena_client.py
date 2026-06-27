import httpx
from src.config import settings
from src.services.proxy_pool import proxy_pool
from src.utils.masking import get_random_user_agent

class ArenaClient:
    def __init__(self, account):
        self.token = account.arena_token

    async def chat(self, prompt: str, model: str, web_search: bool = False) -> dict | None:
        proxy = await proxy_pool.get_proxy()
        async with httpx.AsyncClient(proxies=proxy, timeout=settings.ARENA_API_TIMEOUT) as client:
            headers = {
                "Authorization": f"Bearer {self.token}",
                "User-Agent": get_random_user_agent(),
                "Content-Type": "application/json"
            }
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "web_search": web_search
            }
            try:
                r = await client.post(f"{settings.ARENA_BASE_URL}/v1/chat/completions", json=payload, headers=headers)
                if r.status_code == 200:
                    return r.json()
            except Exception:
                pass
        return None

    async def generate_image(self, prompt: str, model: str) -> dict | None:
        proxy = await proxy_pool.get_proxy()
        async with httpx.AsyncClient(proxies=proxy, timeout=settings.ARENA_API_TIMEOUT) as client:
            headers = {
                "Authorization": f"Bearer {self.token}",
                "User-Agent": get_random_user_agent()
            }
            payload = {"model": model, "prompt": prompt, "n": 1}
            try:
                r = await client.post(f"{settings.ARENA_BASE_URL}/v1/images/generations", json=payload, headers=headers)
                if r.status_code == 200:
                    return r.json()
            except Exception:
                pass
        return None
