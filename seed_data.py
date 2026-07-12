"""
电商价格监控 - 种子数据脚本

生成模拟商品和价格历史数据到 MySQL，无需实际爬取即可体验仪表盘。

用法：
    cd ecommerce-monitor
    python seed_data.py
"""
import sys
import random
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from database import DatabaseManager
from database.models import Product, PriceHistory

# ── 模拟商品数据 ──
PRODUCT_SEEDS = {
    "手机": [
        ("iPhone 16 Pro Max 256GB 原色钛金属", "Apple旗舰店", 8999, 9999, 89000, "https://img.dangdang.com/phone/iphone16.jpg", "https://product.dangdang.com/10000001.html"),
        ("华为 Mate 70 Pro 昆仑玻璃版", "华为官方旗舰店", 6999, 7999, 123000, "https://img.dangdang.com/phone/huawei_mate70.jpg", "https://product.dangdang.com/10000002.html"),
        ("小米 15 Ultra 骁龙8至尊版", "小米官方旗舰店", 5299, 5999, 156000, "https://img.dangdang.com/phone/xiaomi15u.jpg", "https://product.dangdang.com/10000003.html"),
        ("OPPO Find X8 Pro 哈苏影像", "OPPO旗舰店", 4999, 5499, 67000, "https://img.dangdang.com/phone/oppo_x8.jpg", "https://product.dangdang.com/10000004.html"),
        ("vivo X200 Pro 蔡司超级长焦", "vivo旗舰店", 4799, 5299, 54000, "https://img.dangdang.com/phone/vivo_x200.jpg", "https://product.dangdang.com/10000005.html"),
        ("三星 Galaxy S25 Ultra", "三星旗舰店", 9699, 10999, 45000, "https://img.dangdang.com/phone/s25u.jpg", "https://product.dangdang.com/10000006.html"),
        ("荣耀 Magic7 Pro 青海湖电池", "荣耀旗舰店", 5699, 6299, 38000, "https://img.dangdang.com/phone/honor_m7.jpg", "https://product.dangdang.com/10000007.html"),
        ("一加 13 哈苏大师影像", "一加旗舰店", 4299, 4799, 72000, "https://img.dangdang.com/phone/oneplus13.jpg", "https://product.dangdang.com/10000008.html"),
    ],
    "笔记本电脑": [
        ("MacBook Pro 14英寸 M4 Pro芯片 24GB/1TB", "Apple旗舰店", 14999, 16999, 34000, "https://img.dangdang.com/laptop/mbp14.jpg", "https://product.dangdang.com/20000001.html"),
        ("ThinkPad X1 Carbon Gen 12 酷睿Ultra7", "ThinkPad旗舰店", 10999, 12999, 28000, "https://img.dangdang.com/laptop/x1c12.jpg", "https://product.dangdang.com/20000002.html"),
        ("华为 MateBook X Pro 2025 酷睿Ultra9", "华为官方旗舰店", 11999, 13999, 41000, "https://img.dangdang.com/laptop/matebook_xpro.jpg", "https://product.dangdang.com/20000003.html"),
        ("ROG 幻16 Air 锐龙AI9 RTX4070", "ROG旗舰店", 13999, 15999, 19000, "https://img.dangdang.com/laptop/rog_g16.jpg", "https://product.dangdang.com/20000004.html"),
        ("小米笔记本 Pro 16 酷睿Ultra5", "小米官方旗舰店", 5999, 6999, 52000, "https://img.dangdang.com/laptop/mibook16.jpg", "https://product.dangdang.com/20000005.html"),
        ("联想 小新Pro 16 锐龙R7-8845H", "联想官方旗舰店", 4999, 5699, 87000, "https://img.dangdang.com/laptop/xiaoxin16.jpg", "https://product.dangdang.com/20000006.html"),
    ],
    "耳机": [
        ("AirPods Pro 3 主动降噪 USB-C", "Apple旗舰店", 1799, 1999, 210000, "https://img.dangdang.com/earphone/app3.jpg", "https://product.dangdang.com/30000001.html"),
        ("Sony WF-1000XM6 真无线降噪", "Sony旗舰店", 1699, 1999, 89000, "https://img.dangdang.com/earphone/sony_xm6.jpg", "https://product.dangdang.com/30000002.html"),
        ("华为 FreeBuds Pro 4 星闪连接", "华为官方旗舰店", 1199, 1399, 134000, "https://img.dangdang.com/earphone/huawei_fb4.jpg", "https://product.dangdang.com/30000003.html"),
        ("Bose QC Ultra 头戴式降噪耳机", "Bose旗舰店", 2499, 2999, 45000, "https://img.dangdang.com/earphone/bose_qcu.jpg", "https://product.dangdang.com/30000004.html"),
        ("小米 Buds 5 Pro 空间音频", "小米官方旗舰店", 699, 799, 167000, "https://img.dangdang.com/earphone/mi_buds5.jpg", "https://product.dangdang.com/30000005.html"),
    ],
    "显示器": [
        ("Dell U4025QW 40英寸 5K2K IPS Black", "Dell旗舰店", 8999, 10999, 12000, "https://img.dangdang.com/monitor/dell_u40.jpg", "https://product.dangdang.com/40000001.html"),
        ("LG 32GQ950 32英寸 4K 160Hz NanoIPS", "LG旗舰店", 5499, 6499, 23000, "https://img.dangdang.com/monitor/lg_32gq.jpg", "https://product.dangdang.com/40000002.html"),
        ("三星 Odyssey G9 49英寸 双QHD 240Hz", "三星旗舰店", 7999, 9999, 8900, "https://img.dangdang.com/monitor/sam_g9.jpg", "https://product.dangdang.com/40000003.html"),
        ("AOC U27U3D 27英寸 4K Type-C 90W", "AOC旗舰店", 1999, 2499, 34000, "https://img.dangdang.com/monitor/aoc_u27.jpg", "https://product.dangdang.com/40000004.html"),
    ],
    "键盘": [
        ("Logitech MX Keys S 无线蓝牙键盘", "罗技旗舰店", 699, 799, 78000, "https://img.dangdang.com/keyboard/mxkeys.jpg", "https://product.dangdang.com/50000001.html"),
        ("Keychron Q3 Max 客制化机械键盘", "Keychron旗舰店", 899, 999, 23000, "https://img.dangdang.com/keyboard/kq3max.jpg", "https://product.dangdang.com/50000002.html"),
        ("NuPhy Air75 V2 矮轴机械键盘", "NuPhy旗舰店", 699, 799, 34000, "https://img.dangdang.com/keyboard/air75.jpg", "https://product.dangdang.com/50000003.html"),
    ],
}


def generate_price_history(base_price: float, product_id: str, days: int = 30):
    """为商品生成价格历史（带波动）"""
    records = []
    now = datetime.now()

    for i in range(days):
        day = now - timedelta(days=days - i)
        # 价格在基准价的 ±8% 范围内波动，偶尔有大幅波动
        if random.random() < 0.08:
            # 8% 概率出现大波动（模拟促销/涨价）
            factor = random.uniform(0.82, 1.18)
        else:
            factor = random.uniform(0.95, 1.05)

        price = round(base_price * factor, 2)
        records.append(PriceHistory(
            product_id=product_id,
            platform="dangdang",
            price=price,
            crawl_time=day,
            in_stock=1,
        ))

    # 确保最新价格接近设定价格
    records[-1].price = base_price
    return records


def main():
    db = DatabaseManager()
    db.create_tables()
    session = db.get_session()

    try:
        # 清空旧数据
        session.query(PriceHistory).delete()
        session.query(Product).delete()
        session.commit()
        print("已清空旧数据")

        product_count = 0
        history_count = 0

        for keyword, products in PRODUCT_SEEDS.items():
            for title, shop, price, orig_price, comments, img, url in products:
                product_id = url.split("/")[-1].replace(".html", "")

                product = Product(
                    platform="dangdang",
                    product_id=product_id,
                    title=title,
                    current_price=price,
                    original_price=orig_price,
                    shop_name=shop,
                    image_url=img,
                    detail_url=url,
                    comment_count=comments + random.randint(-500, 500),
                    good_rate=f"{random.randint(94, 99)}%",
                    keyword=keyword,
                    first_seen=datetime.now() - timedelta(days=random.randint(30, 180)),
                    last_updated=datetime.now(),
                    is_active=1,
                )
                session.add(product)
                product_count += 1

                # 生成价格历史
                history_days = random.randint(15, 45)
                history_records = generate_price_history(price, product_id, history_days)
                session.add_all(history_records)
                history_count += len(history_records)

        session.commit()
        print(f"\n✓ 种子数据写入完成！")
        print(f"  商品: {product_count} 条")
        print(f"  价格历史: {history_count} 条")
        print(f"  覆盖关键词: {', '.join(PRODUCT_SEEDS.keys())}")

    except Exception as e:
        session.rollback()
        print(f"✗ 写入失败: {e}")
        raise
    finally:
        session.close()
        db.close()


if __name__ == "__main__":
    main()
