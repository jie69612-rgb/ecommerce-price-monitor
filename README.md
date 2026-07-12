# 电商价格监控与分析平台

基于 Playwright 的电商商品价格自动化采集与监控系统，支持 **京东、当当**，配套降价预警与可视化分析仪表盘。

## 技术栈

| 层级 | 技术 |
|------|------|
| 采集 | Playwright（Chromium 浏览器自动化） |
| 反检测 | 浏览器指纹伪装 · stealth.js注入 · 随机视口 · UA轮换 |
| 存储 | MySQL + SQLAlchemy ORM（商品表 + 价格历史表） |
| 调度 | APScheduler 定时采集 |
| 分析 | Pandas · Plotly |
| 前端 | Streamlit 仪表盘（降价预警 + 趋势图） |

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 安装 Chromium 浏览器（必须！）
playwright install chromium

# 初始化数据库
python main.py --keywords "test" --init-db

# 采集数据
python main.py --keywords "手机,笔记本电脑,耳机" --platform dangdang --pages 3

# 定时采集（每6小时）
python main.py --schedule --keywords "手机,笔记本电脑" --interval 6

# 启动仪表盘
cd ../price-analyzer
pip install -r requirements.txt
python main.py --dashboard
# 打开 http://localhost:8501
```

## 项目结构

```
ecommerce-monitor/
  main.py                 入口（支持命令行参数）
  config.py               全局配置
  database/
    connection.py         MySQL 连接池（SQLAlchemy）
    models.py             数据模型（Product + PriceHistory）
  crawlers/
    base.py               基类（反检测、代理池）
    jd.py                 京东爬虫
    dangdang.py           当当爬虫
  middleware/
    proxy_manager.py      代理池管理
    stealth.py            浏览器指纹伪装
```

## 功能页面

- KPI 概览（商品总数、均价、最低价、最高价）
- 价格趋势折线图
- 降价三级预警（>20%红色 / >10%黄色 / 其他绿色）
