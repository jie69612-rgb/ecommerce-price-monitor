"""Proxy pool manager"""
import random
import httpx
from loguru import logger
from config import PROXY_CONFIG


class ProxyManager:
    def __init__(self):
        self.proxies = list(PROXY_CONFIG["fallback_proxies"])
        self.pool_url = PROXY_CONFIG["pool_url"]

    async def fetch_from_pool(self):
        if not self.pool_url:
            return
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(self.pool_url)
                if resp.status_code == 200:
                    new_proxies = resp.json()
                    if isinstance(new_proxies, list):
                        self.proxies = new_proxies
                        logger.info(f"Proxy pool updated: {len(new_proxies)} proxies")
        except Exception as e:
            logger.warning(f"Proxy fetch failed: {e}")

    def get_random_proxy(self):
        if not self.proxies:
            return None
        proxy = random.choice(self.proxies)
        if isinstance(proxy, str):
            return {"server": proxy}
        return proxy

    def mark_failed(self, proxy):
        if proxy in self.proxies:
            self.proxies.remove(proxy)

    def __len__(self):
        return len(self.proxies)
