"""E-commerce Price Monitor - Main entry point

Usage:
    python main.py --keywords "phone,laptop" --platform dangdang --pages 3
    python main.py --keywords "phone" --init-db
    python main.py --schedule --keywords "phone" --interval 6
"""
import sys
import asyncio
import argparse
from pathlib import Path

from loguru import logger

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logger.remove()
logger.add(
    LOG_DIR / "crawler.log",
    rotation="10 MB",
    retention="7 days",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
)
logger.add(sys.stdout, level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}")


async def run_once(platform: str, keywords: list):
    if platform == "dangdang":
        from crawlers.dangdang import DangdangCrawler
        crawler = DangdangCrawler()
    elif platform == "jd":
        from crawlers.jd import JDCrawler
        crawler = JDCrawler()
    else:
        logger.error(f"Unsupported platform: {platform}")
        return
    await crawler.run(keywords)


async def run_schedule(platform: str, keywords: list, hours: int):
    import time

    interval = hours * 3600
    logger.info(f"Schedule mode | platform: {platform} | interval: {hours}h | keywords: {keywords}")

    while True:
        logger.info("=" * 40)
        logger.info("New crawl cycle starting")
        await run_once(platform, keywords)
        logger.info(f"Waiting {hours}h for next cycle...")
        time.sleep(interval)


def parse_args():
    parser = argparse.ArgumentParser(description="E-commerce Price Monitor")
    parser.add_argument(
        "--keywords", "-k", type=str, required=True,
        help="Search keywords, comma separated: phone,laptop"
    )
    parser.add_argument(
        "--platform", "-p", type=str, default="dangdang",
        choices=["dangdang", "jd"], help="Target platform, default: dangdang"
    )
    parser.add_argument(
        "--pages", type=int, default=3,
        help="Max pages per keyword, default: 3"
    )
    parser.add_argument(
        "--schedule", "-s", action="store_true",
        help="Enable scheduled crawl mode"
    )
    parser.add_argument(
        "--interval", type=int, default=6,
        help="Schedule interval in hours, default: 6"
    )
    parser.add_argument(
        "--init-db", action="store_true",
        help="Initialize database tables"
    )
    return parser.parse_args()


async def main():
    args = parse_args()
    keywords = [k.strip() for k in args.keywords.split(",") if k.strip()]

    if args.init_db:
        from database import DatabaseManager
        db = DatabaseManager()
        db.create_tables()
        logger.info("Database tables initialized")
        return

    from config import CRAWLER_CONFIG
    CRAWLER_CONFIG["max_pages"] = args.pages

    if args.schedule:
        await run_schedule(args.platform, keywords, args.interval)
    else:
        await run_once(args.platform, keywords)


if __name__ == "__main__":
    asyncio.run(main())
