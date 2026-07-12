@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ===================================
echo   电商价格监控 (ecommerce-monitor)
echo ===================================
echo.
echo   [1] 京东采集 (手机/笔记本/耳机)
echo   [2] 自定义关键词采集
echo   [3] 定时采集 (每6小时)
echo   [4] 初始化数据库
echo   [5] 安装依赖 + Playwright浏览器
echo   [0] 退出
echo.
set /p choice="请输入选项: "
if "%choice%"=="1" python main.py --keywords "手机,笔记本电脑,耳机" --platform jd --pages 3
if "%choice%"=="2" (
    set /p kw="请输入关键词(逗号分隔): "
    python main.py --keywords "%kw%" --platform jd --pages 3
)
if "%choice%"=="3" python main.py --schedule --keywords "手机,笔记本电脑" --interval 6
if "%choice%"=="4" python main.py --keywords "test" --init-db
if "%choice%"=="5" (
    pip install -r requirements.txt
    playwright install chromium
)
if "%choice%"=="0" exit
pause
