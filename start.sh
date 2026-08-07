#!/usr/bin/env bash
# 一键启动 rent-app：后端 FastAPI + 前端 Vite
# 用法: ./start.sh        启动（Ctrl+C 停止全部）
#       ./start.sh stop   停止服务
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT/backend"
FRONTEND_DIR="$ROOT/frontend"
LOG_DIR="$ROOT/.run"
URL="http://localhost:5173"

mkdir -p "$LOG_DIR"

stop_all() {
  pkill -f 'uvicorn main:app' 2>/dev/null || true
  pkill -f 'rent-app/frontend.*node_modules/.bin/vite' 2>/dev/null || true
}

if [ "${1:-}" = "stop" ]; then
  stop_all
  echo "==> 服务已停止"
  exit 0
fi

echo "==> 启动后端 FastAPI ..."
(cd "$BACKEND_DIR" && exec .venv/bin/uvicorn main:app --reload --port 8000) >"$LOG_DIR/backend.log" 2>&1 &

echo "==> 启动前端 Vite ..."
(cd "$FRONTEND_DIR" && exec npm run dev) >"$LOG_DIR/frontend.log" 2>&1 &

cleanup() {
  echo ""
  echo "==> 正在停止服务 ..."
  stop_all
  echo "==> 已停止"
}
trap cleanup INT TERM EXIT

wait_for() {
  local name="$1" port="$2" tries=0
  while [ $tries -lt 60 ]; do
    if curl --noproxy '*' -s -o /dev/null --max-time 2 "http://127.0.0.1:${port}/"; then
      echo "==> $name 已就绪 (http://127.0.0.1:${port})"
      return 0
    fi
    tries=$((tries + 1))
    sleep 1
  done
  echo "==> 警告: $name 启动超时，请查看日志 $LOG_DIR/backend.log / $LOG_DIR/frontend.log"
  return 1
}

wait_for "后端" 8000
wait_for "前端" 5173

echo ""
echo "================================================"
echo "  启动成功！请在浏览器打开: $URL"
echo "  按 Ctrl+C 停止全部服务"
echo "================================================"

if command -v xdg-open >/dev/null 2>&1; then
  (xdg-open "$URL" >/dev/null 2>&1 &) || true
fi

while true; do sleep 3600; done
