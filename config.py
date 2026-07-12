# -*- coding: utf-8 -*-
"""
Global config for ecommerce price monitor
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "123456"),
    "database": os.getenv("DB_NAME", "ecommerce_monitor"),
    "charset": "utf8mb4",
    "pool_size": 5,
    "pool_recycle": 3600,
}

REDIS_CONFIG = {
    "host": os.getenv("REDIS_HOST", "127.0.0.1"),
    "port": int(os.getenv("REDIS_PORT", 6379)),
    "db": int(os.getenv("REDIS_DB", 0)),
    "password": os.getenv("REDIS_PASSWORD", ""),
}

PROXY_CONFIG = {
    "enabled": os.getenv("PROXY_ENABLED", "false").lower() == "true",
    "pool_url": os.getenv("PROXY_POOL_URL", ""),
    "fallback_proxies": [],
    "max_retry": 3,
    "timeout": 15,
}

CRAWLER_CONFIG = {
    "headless": True,
    "viewport": {"width": 1920, "height": 1080},
    "request_delay": (1, 3),
    "max_pages": 3,
    "concurrent_keywords": 3,
    "user_agent_type": "random",
}

SCHEDULER_CONFIG = {
    "interval_hours": 6,
}
