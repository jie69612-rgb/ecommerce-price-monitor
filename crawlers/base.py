"""Base crawler - Playwright browser lifecycle (Windows compatible)"""
import asyncio
import random
from abc import ABC, abstractmethod
from contextlib import asynccontextmanager

from playwright.async_api import async_playwright
from loguru import logger

from config import CRAWLER_CONFIG, PROXY_CONFIG
from middleware import FingerprintProtector, ProxyManager
from database import DatabaseManager


class BaseCrawler(ABC):
    def __init__(self, platform_name: str):
        self.platform_name = platform_name
        self.db = DatabaseManager()
        self.proxy_manager = ProxyManager()
        self.browser = None
        self.context = None
        self.playwright = None
        self._stats = {
            "pages_crawled": 0,
            "products_found": 0,
            "products_new": 0,
            "errors": 0,
        }

    async def start_browser(self):
        """Launch browser using system Chrome (Windows compatible)"""
        self.playwright = await async_playwright().start()

        proxy = None
        if PROXY_CONFIG["enabled"]:
            proxy = self.proxy_manager.get_random_proxy()

        # Use system Chrome instead of Playwright's Chromium headless shell
        browser_config = {
            "headless": CRAWLER_CONFIG["headless"],
            "channel": "chrome",
        }
        if proxy:
            browser_config["proxy"] = proxy

        self.browser = await self.playwright.chromium.launch(**browser_config)

        viewport = FingerprintProtector.get_random_viewport()
        context_config = {
            "viewport": viewport,
            "user_agent": self._random_ua(),
            "locale": "zh-CN",
        }
        self.context = await self.browser.new_context(**context_config)
        logger.info(f"Browser launched for {self.platform_name}")

    async def close_browser(self):
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("Browser closed")

    @asynccontextmanager
    async def new_page(self):
        page = await self.context.new_page()
        await FingerprintProtector.apply_stealth(page)
        try:
            yield page
        finally:
            await page.close()

    async def safe_goto(self, page, url: str, retry: int = 3):
        for attempt in range(retry):
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                await asyncio.sleep(2)
                return True
            except Exception as e:
                logger.warning(f"Page load failed ({attempt+1}/{retry}): {e}")
                if attempt == retry - 1:
                    return False
                await asyncio.sleep(2 ** attempt)
        return False

    async def random_delay(self):
        min_d, max_d = CRAWLER_CONFIG["request_delay"]
        delay = random.uniform(min_d, max_d)
        await asyncio.sleep(delay)

    async def scroll_page(self, page):
        for _ in range(random.randint(1, 3)):
            scroll_distance = random.randint(200, 500)
            await page.evaluate(f"window.scrollBy(0, {scroll_distance})")
            await asyncio.sleep(random.uniform(0.3, 1.0))

    def _random_ua(self):
        ua_list = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0",
        ]
        return random.choice(ua_list)

    def get_stats(self):
        return self._stats.copy()

    @abstractmethod
    async def search(self, keyword: str, max_pages: int = None):
        pass

    @abstractmethod
    async def parse_product(self, element):
        pass

    @abstractmethod
    def extract_product_id(self, data: dict) -> str:
        pass
