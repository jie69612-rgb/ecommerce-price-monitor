"""
Dangdang crawler - search and collect product listings
Uses Playwright for JS rendering, with anti-fingerprint protection
"""
import re
import asyncio
from datetime import datetime
from urllib.parse import quote

from loguru import logger

from .base import BaseCrawler
from config import CRAWLER_CONFIG
from database.models import Product, PriceHistory


class DangdangCrawler(BaseCrawler):
    """Dangdang product search crawler"""

    SEARCH_URL = "https://search.dangdang.com/?key={keyword}&page_index={page}&act=input"

    def __init__(self):
        super().__init__("dangdang")

    def extract_product_id(self, data: dict) -> str:
        url = data.get("detail_url", "")
        match = re.search(r"product_id=(\d+)", url)
        if not match:
            match = re.search(r"/(\d+)\.html", url)
        return match.group(1) if match else ""

    async def parse_product(self, element):
        try:
            # Title
            title_el = await element.query_selector(".name a, .pic a")
            title = ""
            if title_el:
                title = (await title_el.get_attribute("title")) or ""
                if not title:
                    title = await title_el.inner_text()
                title = title.strip()

            # Price
            price_el = await element.query_selector(".price_n, .search_now_price, .price .rob")
            price_text = ""
            if price_el:
                price_text = await price_el.inner_text()
            price = self._parse_price(price_text)

            # Original price
            orig_el = await element.query_selector(".search_pre_price, .price .del")
            original_price = price
            if orig_el:
                orig_text = await orig_el.inner_text()
                original_price = self._parse_price(orig_text) or price

            # Comment count
            comment_el = await element.query_selector(".search_comment_num, .star a")
            comment_count = 0
            if comment_el:
                comment_text = await comment_el.inner_text()
                comment_count = self._parse_number(comment_text)

            # Image
            img_el = await element.query_selector(".pic img")
            image_url = ""
            if img_el:
                src = await img_el.get_attribute("src")
                data_src = await img_el.get_attribute("data-original")
                image_url = (src or data_src or "").replace("http:", "https:")

            # Detail URL
            link_el = await element.query_selector("a.pic, .name a")
            detail_url = ""
            if link_el:
                href = await link_el.get_attribute("href")
                if href:
                    detail_url = f"https:{href}" if href.startswith("//") else href

            # Shop / publisher
            shop_el = await element.query_selector(".search_shangjia, .publisher_info")
            shop_name = ""
            if shop_el:
                shop_text = await shop_el.inner_text()
                shop_name = shop_text.strip().replace("自营", "当当自营")

            if not title or price <= 0:
                return None

            return {
                "title": title,
                "current_price": price,
                "original_price": original_price,
                "shop_name": shop_name or "当当",
                "image_url": image_url,
                "detail_url": detail_url,
                "comment_count": comment_count,
            }
        except Exception as e:
            logger.debug(f"Parse product failed: {e}")
            return None

    async def search(self, keyword: str, max_pages: int = None):
        if max_pages is None:
            max_pages = CRAWLER_CONFIG["max_pages"]

        logger.info(f"Searching: '{keyword}' on Dangdang | max pages: {max_pages}")
        all_products = []

        for page_num in range(1, max_pages + 1):
            search_url = self.SEARCH_URL.format(
                keyword=quote(keyword), page=page_num
            )

            async with self.new_page() as page:
                success = await self.safe_goto(page, search_url)
                if not success:
                    logger.warning(f"Page {page_num} load failed, skipping")
                    self._stats["errors"] += 1
                    continue

                await self.random_delay()
                await self.scroll_page(page)

                # Dangdang product selectors
                product_selectors = [
                    "ul.bigimg > li",
                    "#search_nature_rg ul li",
                    ".con li",
                ]

                product_elements = []
                for sel in product_selectors:
                    product_elements = await page.query_selector_all(sel)
                    if product_elements:
                        logger.debug(f"Found products with selector: {sel}")
                        break

                if not product_elements:
                    logger.info(f"Page {page_num}: no products found, end reached")
                    break

                page_products = 0
                for element in product_elements:
                    data = await self.parse_product(element)
                    if data is None:
                        continue

                    data["keyword"] = keyword
                    data["platform"] = "dangdang"
                    data["product_id"] = self.extract_product_id(data)

                    if data["product_id"]:
                        all_products.append(data)
                        page_products += 1

                self._stats["pages_crawled"] += 1
                logger.info(f"Page {page_num}/{max_pages} done | items: {page_products}")

                if page_products == 0:
                    break

                await self.random_delay()

        self._stats["products_found"] = len(all_products)
        logger.info(f"Search '{keyword}' complete | found {len(all_products)} products")
        return all_products

    async def save_products(self, products: list):
        session = self.db.get_session()
        saved_count = 0

        try:
            for product_data in products:
                pid = product_data["product_id"]
                existing = session.query(Product).filter_by(
                    platform="dangdang", product_id=pid
                ).first()

                if existing:
                    old_price = existing.current_price
                    existing.title = product_data["title"]
                    existing.current_price = product_data["current_price"]
                    existing.shop_name = product_data.get("shop_name", "")
                    existing.image_url = product_data.get("image_url", "")
                    existing.comment_count = product_data.get("comment_count", 0)
                    existing.last_updated = datetime.now()
                    existing.is_active = 1

                    if old_price and old_price != product_data["current_price"]:
                        history = PriceHistory(
                            product_id=pid,
                            platform="dangdang",
                            price=product_data["current_price"],
                            crawl_time=datetime.now(),
                        )
                        session.add(history)
                else:
                    product = Product(
                        platform="dangdang",
                        product_id=pid,
                        title=product_data["title"],
                        current_price=product_data["current_price"],
                        original_price=product_data.get("original_price"),
                        shop_name=product_data.get("shop_name", ""),
                        image_url=product_data.get("image_url", ""),
                        detail_url=product_data.get("detail_url", ""),
                        comment_count=product_data.get("comment_count", 0),
                        keyword=product_data.get("keyword", ""),
                        first_seen=datetime.now(),
                        last_updated=datetime.now(),
                    )
                    session.add(product)
                    saved_count += 1

            session.commit()
            self._stats["products_new"] = saved_count
            logger.info(f"Save done | new: {saved_count} | updated: {len(products) - saved_count}")
        except Exception as e:
            session.rollback()
            logger.error(f"Save failed: {e}")
            raise
        finally:
            session.close()

    def _parse_price(self, text: str) -> float:
        if not text:
            return 0.0
        text = text.strip().replace(" ", "").replace(",", "").replace("&yen;", "")
        import re
        numbers = re.findall(r'\d+\.?\d*', text)
        return float(numbers[0]) if numbers else 0.0

    def _parse_number(self, text: str) -> int:
        if not text:
            return 0
        text = text.strip().replace("+", "").replace("条评论", "").replace("评论", "")
        import re
        if "万" in text:
            num = float(re.sub(r'[^\d.]', '', text))
            return int(num * 10000)
        numbers = re.findall(r'\d+', text)
        return int(numbers[0]) if numbers else 0

    async def run(self, keywords: list):
        logger.info(f"Dangdang crawler starting | keywords: {keywords}")
        await self.start_browser()

        try:
            for keyword in keywords:
                products = await self.search(keyword)
                if products:
                    await self.save_products(products)
                await asyncio.sleep(2)
        finally:
            await self.close_browser()

        stats = self.get_stats()
        logger.info(
            f"Crawl complete | pages: {stats['pages_crawled']} | "
            f"products: {stats['products_found']} | new: {stats['products_new']}"
        )
        return stats
