import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional
from loguru import logger
import httpx
from sqlalchemy import select
from src.config import settings
from src.database import async_session
from src.models.proxy import Proxy

class ProxyPool:
    def __init__(self):
        self.proxies: list[Proxy] = []
        self._lock = asyncio.Lock()

    async def load_and_validate(self):
        if not settings.USE_PROXIES:
            return
        file_path = Path(settings.PROXY_FILE)
        if not file_path.exists():
            logger.warning(f"Файл прокси не найден: {settings.PROXY_FILE}")
            return

        with open(file_path, "r", encoding="utf-8") as f:
            raw = [line.strip() for line in f if line.strip() and not line.startswith("#")]

        async with async_session() as db:
            for p_str in raw:
                res = await db.execute(select(Proxy).where(Proxy.url == p_str))
                proxy = res.scalar_one_or_none()
                if not proxy:
                    proxy = Proxy(url=p_str, proxy_type=settings.PROXY_TYPE)
                    db.add(proxy)
            await db.commit()

        await self.check_all_proxies()

    async def check_all_proxies(self):
        async with async_session() as db:
            res = await db.execute(select(Proxy))
            self.proxies = list(res.scalars().all())

        tasks = [self._check_single(p) for p in self.proxies]
        await asyncio.gather(*tasks, return_exceptions=True)

    async def _check_single(self, proxy: Proxy):
        transport = None
        if "socks" in proxy.url.lower():
            from httpx_socks import AsyncProxyTransport
            transport = AsyncProxyTransport.from_url(proxy.url)
        
        proxies_arg = None if transport else {"all://": proxy.url}
        try:
            start = datetime.now()
            async with httpx.AsyncClient(transport=transport, proxies=proxies_arg, timeout=settings.PROXY_CHECK_TIMEOUT) as client:
                r = await client.get(settings.PROXY_CHECK_URL)
                latency = (datetime.now() - start).total_seconds() * 1000
                if r.status_code == 200:
                    proxy.is_working = True
                    proxy.latency = int(latency)
                    proxy.success_count += 1
                    proxy.fail_count = 0
                else:
                    raise Exception()
        except Exception:
            proxy.fail_count += 1
            if proxy.fail_count >= settings.PROXY_MAX_FAILS:
                proxy.is_working = False

        proxy.last_checked = datetime.utcnow()
        async with async_session() as db:
            await db.merge(proxy)
            await db.commit()

    async def get_proxy(self) -> Optional[dict]:
        if not settings.USE_PROXIES or not self.proxies:
            return None
        async with self._lock:
            working = [p for p in self.proxies if p.is_working]
            if not working:
                return None
            proxy = min(working, key=lambda x: x.latency or 9999)
            proxy.use_count += 1
            return {"all://": proxy.url}

proxy_pool = ProxyPool()
