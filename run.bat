@echo off
chcp 65001 >nul
echo ========================================
echo 智联招聘爬虫 - 快速启动
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python
    pause
    exit /b 1
)

REM 检查依赖是否安装
python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装依赖包...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)

echo [提示] 开始运行爬虫...
echo.
python zhilian_scraper.py

echo.
echo ========================================
echo 运行完成！
echo ========================================
pause

