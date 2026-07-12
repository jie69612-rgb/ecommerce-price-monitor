"""Data models: Product and PriceHistory"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Index
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    platform = Column(String(20), nullable=False, comment="Platform: jd/taobao/pdd")
    product_id = Column(String(64), nullable=False, comment="Platform product ID")
    title = Column(String(500), nullable=False, comment="Product title")
    current_price = Column(Float, comment="Current price")
    original_price = Column(Float, comment="Original/MSRP price")
    shop_name = Column(String(200), comment="Shop name")
    image_url = Column(String(500), comment="Product image URL")
    detail_url = Column(String(500), comment="Product detail page URL")
    comment_count = Column(Integer, default=0, comment="Comment count")
    good_rate = Column(String(10), comment="Positive rate")
    category = Column(String(100), comment="Category")
    keyword = Column(String(100), comment="Search keyword")
    first_seen = Column(DateTime, default=datetime.now, comment="First seen time")
    last_updated = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="Last updated")
    is_active = Column(Integer, default=1, comment="1=active 0=delisted")

    __table_args__ = (
        Index("idx_platform_product", "platform", "product_id", unique=True),
        Index("idx_keyword", "keyword"),
        Index("idx_last_updated", "last_updated"),
    )

    def to_dict(self):
        return {
            "platform": self.platform,
            "product_id": self.product_id,
            "title": self.title,
            "current_price": self.current_price,
            "original_price": self.original_price,
            "shop_name": self.shop_name,
            "image_url": self.image_url,
            "detail_url": self.detail_url,
            "comment_count": self.comment_count,
            "good_rate": self.good_rate,
            "category": self.category,
            "keyword": self.keyword,
            "first_seen": self.first_seen.isoformat() if self.first_seen else None,
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
        }


class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String(64), nullable=False, comment="Platform product ID")
    platform = Column(String(20), nullable=False, comment="Platform")
    price = Column(Float, nullable=False, comment="Price at crawl time")
    crawl_time = Column(DateTime, default=datetime.now, comment="Crawl timestamp")
    in_stock = Column(Integer, default=1, comment="1=in stock 0=out of stock")

    __table_args__ = (
        Index("idx_ph_product", "product_id", "platform"),
        Index("idx_ph_crawl_time", "crawl_time"),
    )
