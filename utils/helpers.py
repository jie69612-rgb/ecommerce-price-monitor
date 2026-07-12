"""Utility helpers for text cleaning and formatting"""
import re
import hashlib
from datetime import datetime, timedelta


def generate_fingerprint(*args) -> str:
    raw = "|".join(str(a) for a in args)
    return hashlib.md5(raw.encode()).hexdigest()


def clean_text(text: str, max_len: int = 200) -> str:
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text[:max_len]


def format_price(price: float) -> str:
    if price >= 10000:
        return f"${price/10000:.2f}w"
    return f"${price:.2f}"


def time_ago(dt: datetime) -> str:
    now = datetime.now()
    diff = now - dt
    if diff < timedelta(minutes=1):
        return "just now"
    elif diff < timedelta(hours=1):
        return f"{diff.seconds // 60}m ago"
    elif diff < timedelta(days=1):
        return f"{diff.seconds // 3600}h ago"
    elif diff < timedelta(days=30):
        return f"{diff.days}d ago"
    else:
        return dt.strftime("%Y-%m-%d")


def chunk_list(lst: list, size: int):
    for i in range(0, len(lst), size):
        yield lst[i:i + size]
