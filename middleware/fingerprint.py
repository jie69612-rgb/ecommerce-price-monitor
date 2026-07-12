"""Browser fingerprint protector - evades bot detection"""
import random
from loguru import logger


class FingerprintProtector:
    STEALTH_SCRIPTS = [
        """
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        """,
        """
        window.chrome = { runtime: {} };
        """,
        """
        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5],
        });
        """,
        """
        Object.defineProperty(navigator, 'languages', {
            get: () => ['zh-CN', 'zh', 'en'],
        });
        """,
        """
        Object.defineProperty(navigator, 'hardwareConcurrency', {
            get: () => 8,
        });
        """,
        """
        delete window.callPhantom;
        delete window._phantom;
        delete window.__phantomas;
        """,
    ]

    @classmethod
    def get_random_viewport(cls):
        viewports = [
            {"width": 1920, "height": 1080},
            {"width": 1366, "height": 768},
            {"width": 1440, "height": 900},
            {"width": 1536, "height": 864},
            {"width": 1680, "height": 1050},
        ]
        return random.choice(viewports)

    @classmethod
    async def apply_stealth(cls, page):
        for script in cls.STEALTH_SCRIPTS:
            try:
                await page.add_init_script(script)
            except Exception as e:
                logger.warning(f"Stealth script failed: {e}")

    @classmethod
    def get_launch_args(cls):
        """Windows-compatible launch args (no --no-sandbox on Windows)"""
        return [
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage",
            "--disable-infobars",
            "--disable-extensions",
            "--disable-gpu",
            "--disable-web-security",
        ]
