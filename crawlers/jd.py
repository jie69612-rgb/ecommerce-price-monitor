"""JD.com search crawler - NOTE: Requires login/solving anti-bot challenges.
This crawler is retained for architecture demonstration. Dangdang is the primary target."""
import re
import asyncio
from datetime import datetime
from urllib.parse import quote

from loguru import logger

from .base import BaseCrawler
from config import CRAWLER_CONFIG
from database.models import Product, PriceHistory


class JDCrawler(BaseCrawler):
    """JD product search crawler (requires anti-bot bypass)"""

    JD_SEARCH = "https://search.jd.com/Search?keyword={keyword}&page={page}"

    def __init__(self):
        super().__init__("jd")

    def extract_product_id(self, data: dict) -> str:
        url = data.get("detail_url", "")
        match = re.search(r'(\d{6,})', url)
        return match.group(1) if match else ""

    async def parse_product(self, element):
        try:
            title_el = await element.query_selector(".p-name em, .p-name a")
            title = await title_el.inner_text() if title_el else ""
            title = title.strip()

            price_el = await element.query_selector(".p-price i, .p-price strong")
            price_text = await price_el.inner_text() if price_el else "0"
            price = self._parse_price(price_text)

            shop_el = await element.query_selector(".p-shop a, .p-shop span")
            shop_name = await shop_el.inner_text() if shop_el else ""

            comment_el = await element.query_selector(".p-commit a")
            comment_text = await comment_el.inner_text() if comment_el else "0"
            comment_count = self._parse_number(comment_text)

            img_el = await element.query_selector(".p-img img")
            image_url = ""
            if img_el:
                src = await img_el.get_attribute("src")
                data_src = await img_el.get_attribute("data-lazy-img")
                image_url = src or data_src or ""

            link_el = await element.query_selector(".p-name a")
            detail_url = ""
            if link_el:
                href = await link_el.get_attribute("href")
                if href:
                    detail_url = f"https:{href}" if href.startswith("//") else href

            if not title or price <= 0:
                return None

            return {
                "title": title, "current_price": price,
                "original_price": price, "shop_name": shop_name.strip(),
                "image_url": image_url, "detail_url": detail_url,
                "comment_count": comment_count,
            }
        except Exception as e:
            logger.debug(f"JD parse failed: {e}")
            return None

    async def search(self, keyword: str, max_pages: int = None):
        logger.warning("JD requires login/anti-bot bypass - may return 0 results")
        if max_pages is None:
            max_pages = CRAWLER_CONFIG["max_pages"]
        all_products = []
        for page_num in range(1, max_pages + 1):
            jd_page = 1 if page_num == 1 else (page_num - 1) * 2 + 1
            url = self.JD_SEARCH.format(keyword=quote(keyword), page=jd_page)
            async with self.new_page() as page:
                success = await self.safe_goto(page, url)
                if not success:
                    continue
                await self.random_delay()
                elements = await page.query_selector_all(".gl-item")
                if not elements:
                    break
                for el in elements:
                    data = await self.parse_product(el)
                    if data:
                        data["keyword"] = keyword
                        data["platform"] = "jd"
                        data["product_id"] = self.extract_product_id(data)
                        if data["product_id"]:
                            all_products.append(data)
                self._stats["pages_crawled"] += 1
                await self.random_delay()
        self._stats["products_found"] = len(all_products)
        return all_products

    async def save_products(self, products: list):
        session = self.db.get_session()
        saved_count = 0
        try:
            for pd_data in products:
                pid = pd_data["product_id"]
                existing = session.query(Product).filter_by(platform="jd", product_id=pid).first()
                if existing:
                    old_price = existing.current_price
                    existing.current_price = pd_data["current_price"]
                    existing.last_updated = datetime.now()
                    if old_price and old_price != pd_data["current_price"]:
                        session.add(PriceHistory(product_id=pid, platform="jd", price=pd_data["current_price"], crawl_time=datetime.now()))
                else:
                    session.add(Product(platform="jd", product_id=pid, title=pd_data["title"], current_price=pd_data["current_price"], shop_name=pd_data.get("shop_name",""), image_url=pd_data.get("image_url",""), detail_url=pd_data.get("detail_url",""), comment_count=pd_data.get("comment_count",0), keyword=pd_data.get("keyword",""), first_seen=datetime.now(), last_updated=datetime.now()))
                    saved_count += 1
            session.commit()
            self._stats["products_new"] = saved_count
        except Exception as e:
            session.rollback()
            logger.error(f"Save failed: {e}")
        finally:
            session.close()

    def _parse_price(self, text: str) -> float:
        text = text.strip().replace(" ", "").replace(",", "")
        numbers = re.findall(r'\d+\.?\d*', text)
        return float(numbers[0]) if numbers else 0.0

    def _parse_number(self, text: str) -> int:
        text = text.strip().replace("+", "")
        if "万" in text:
            return int(float(re.sub(r'[^\d.]', '', text)) * 10000)
        numbers = re.findall(r'\d+', text)
        return int(numbers[0]) if numbers else 0

    async def run(self, keywords: list):
        logger.info(f"JD crawler starting | keywords: {keywords}")
        await self.start_browser()
        try:
            for keyword in keywords:
                products = await self.search(keyword)
                if products:
                    await self.save_products(products)
                await asyncio.sleep(2)
        finally:
            await self.close_browser()
        return self.get_stats()
