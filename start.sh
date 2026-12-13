#!/usr/bin/env bash
# 学校图书借阅系统 —— 一键启动（全栈 Docker）
# 与 start.bat 行为一致：先自检环境，再构建启动；失败即停并打印日志。
set -uo pipefail
cd "$(dirname "$0")"

echo "================================================"
echo "   学校图书借阅系统 - 一键启动（Docker）"
echo "================================================"
echo

if ! command -v docker >/dev/null 2>&1; then
  echo "[错误] 未检测到 docker 命令，请先安装 Docker。"
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "[错误] Docker 守护进程没有运行。"
  echo "       请先启动 Docker Desktop 或 dockerd 后重试。"
  exit 1
fi

if docker compose version >/dev/null 2>&1; then
  COMPOSE=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE=(docker-compose)
else
  echo "[错误] 未检测到 Docker Compose（docker compose 或 docker-compose）。"
  exit 1
fi

echo "[1/3] 使用的命令：${COMPOSE[*]}"
echo

if [ ! -f .env ]; then
  cp .env.example .env
  echo "[2/3] 已根据 .env.example 生成 .env"
  echo "      其中 DB_PASSWORD 默认为 change-me，仅够本地演示；"
  echo "      如需自定义，请编辑 .env 后重新运行本脚本。"
else
  echo "[2/3] 已存在 .env，沿用其中的 DB_PASSWORD。"
fi
echo

echo "[3/3] 构建并启动容器，首次需要下载依赖，约 5-10 分钟..."
if ! "${COMPOSE[@]}" up -d --build; then
  echo
  echo "[失败] 容器启动失败，下面是 app 服务最近的日志："
  "${COMPOSE[@]}" logs --tail 40 app || true
  exit 1
fi

cat <<'EOF'

启动完成，首次启动请等 30-60 秒完成建库与种子数据写入：
  前端      http://localhost:5173
  后端      http://localhost:8080/api
  接口文档  http://localhost:8080/doc.html
  MySQL     localhost:3306   库名 school_library
  账号      admin1 / student1 / teacher1    密码 pass123

停止：docker compose down        停止并清空数据：docker compose down -v
EOF
