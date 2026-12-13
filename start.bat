@echo off
setlocal EnableDelayedExpansion
chcp 936 >nul
cd /d "%~dp0"

echo ================================================
echo    学校图书借阅系统 - 一键启动（Docker）
echo ================================================
echo.

where docker >nul 2>nul
if errorlevel 1 (
    echo [错误] 未检测到 docker 命令。
    echo        请先安装 Docker Desktop，启动后再运行本脚本。
    goto :fail
)

docker info >nul 2>nul
if errorlevel 1 (
    echo [错误] Docker 守护进程没有运行。
    echo        请启动 Docker Desktop，等任务栏鲸鱼图标显示运行中再试。
    goto :fail
)

set "COMPOSE="
docker compose version >nul 2>nul
if not errorlevel 1 (
    set "COMPOSE=docker compose"
) else (
    docker-compose version >nul 2>nul
    if not errorlevel 1 set "COMPOSE=docker-compose"
)
if not defined COMPOSE (
    echo [错误] 未检测到 Docker Compose。
    echo        请升级 Docker Desktop，或单独安装 compose 插件后重试。
    goto :fail
)

echo [1/3] 使用的命令：!COMPOSE!
echo.

if not exist ".env" (
    copy /y ".env.example" ".env" >nul
    echo [2/3] 已根据 .env.example 生成 .env
    echo       其中 DB_PASSWORD 默认为 change-me，仅够本地演示；
    echo       如需自定义，请编辑 .env 后重新运行本脚本。
) else (
    echo [2/3] 已存在 .env，沿用其中的 DB_PASSWORD。
)
echo.

echo [3/3] 构建并启动容器，首次需要下载依赖，约 5-10 分钟...
!COMPOSE! up -d --build
if errorlevel 1 (
    echo.
    echo [失败] 容器启动失败，下面是 app 服务最近的日志：
    !COMPOSE! logs --tail 40 app
    goto :fail
)

echo.
echo 启动完成，首次启动请等 30-60 秒完成建库与种子数据写入：
echo   前端      http://localhost:5173
echo   后端      http://localhost:8080/api
echo   接口文档  http://localhost:8080/doc.html
echo   MySQL     localhost:3306   库名 school_library
echo   账号      admin1 / student1 / teacher1    密码 pass123
echo.
echo 停止：!COMPOSE! down        停止并清空数据：!COMPOSE! down -v
echo.
pause
exit /b 0

:fail
echo.
pause
exit /b 1
