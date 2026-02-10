#!/bin/bash
# HTTPS 启动脚本 - 同时启动前端和后端服务

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 工作目录
PROJECT_DIR="/media/r300/1T/A30335/voice2image/2026_V1"
cd "$PROJECT_DIR"

echo -e "${BLUE}=====================================${NC}"
echo -e "${BLUE}  HTTPS 语音生图平台 启动脚本${NC}"
echo -e "${BLUE}=====================================${NC}"

# 1. 检查 SSL 证书
echo -e "\n${YELLOW}[1/4] 检查 SSL 证书...${NC}"
if [ ! -f "ssl/key.pem" ] || [ ! -f "ssl/cert.pem" ]; then
    echo -e "${RED}错误: SSL 证书不存在！${NC}"
    echo -e "${YELLOW}正在生成自签名证书...${NC}"
    mkdir -p ssl
    cd ssl
    openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365 -nodes \
        -subj "/C=TW/ST=Taiwan/L=Hsinchu/O=ITRI/OU=EOSLR300/CN=140.96.77.13" \
        -addext "subjectAltName=IP:140.96.77.13,IP:127.0.0.1,DNS:localhost"
    cd ..
    echo -e "${GREEN}✓ SSL 证书生成完成${NC}"
else
    echo -e "${GREEN}✓ SSL 证书已存在${NC}"
fi

# 2. 停止现有服务
echo -e "\n${YELLOW}[2/4] 停止现有服务...${NC}"
pkill -f "uvicorn app:app" 2>/dev/null && echo -e "${GREEN}✓ 后端服务已停止${NC}" || echo -e "${YELLOW}  后端未运行${NC}"
pkill -f "vite" 2>/dev/null && echo -e "${GREEN}✓ 前端服务已停止${NC}" || echo -e "${YELLOW}  前端未运行${NC}"
sleep 2

# 3. 启动后端 (FastAPI with uvicorn + SSL)
echo -e "\n${YELLOW}[3/4] 启动后端服务 (HTTPS)...${NC}"
source ~/miniconda3/etc/profile.d/conda.sh
conda activate v2img

# 使用 uvicorn 的 SSL 支持
nohup uvicorn app:app \
    --host 0.0.0.0 \
    --port 5050 \
    --ssl-keyfile=ssl/key.pem \
    --ssl-certfile=ssl/cert.pem \
    --reload \
    > logs/backend_https.log 2>&1 &

BACKEND_PID=$!
echo -e "${GREEN}✓ 后端服务已启动 (PID: $BACKEND_PID)${NC}"
echo -e "  日志: logs/backend_https.log"

# 4. 启动前端 (Vite HTTPS)
echo -e "\n${YELLOW}[4/4] 启动前端服务 (HTTPS)...${NC}"
cd frontend
mkdir -p ../logs
nohup npm run dev -- --host 0.0.0.0 --port 5177 > ../logs/frontend_https.log 2>&1 &
FRONTEND_PID=$!
cd ..
echo -e "${GREEN}✓ 前端服务已启动 (PID: $FRONTEND_PID)${NC}"
echo -e "  日志: logs/frontend_https.log"

# 等待服务启动
echo -e "\n${YELLOW}等待服务启动...${NC}"
sleep 3

# 显示访问信息
echo -e "\n${GREEN}=====================================${NC}"
echo -e "${GREEN}  🎉 HTTPS 服务启动成功！${NC}"
echo -e "${GREEN}=====================================${NC}"
echo -e "\n${BLUE}前端 (HTTPS):${NC}"
echo -e "  本地:   https://localhost:5177"
echo -e "  网络:   https://140.96.77.13:5177"
echo -e "  手机:   https://140.96.77.13:5177"
echo -e "\n${BLUE}后端 API (HTTPS):${NC}"
echo -e "  本地:   https://localhost:5050"
echo -e "  网络:   https://140.96.77.13:5050"
echo -e "  文档:   https://140.96.77.13:5050/docs"
echo -e "\n${YELLOW}📱 手机使用说明:${NC}"
echo -e "  1. 手机浏览器打开: https://140.96.77.13:5177"
echo -e "  2. 浏览器警告: 点击'高级' → '继续访问'（自签名证书）"
echo -e "  3. 授权麦克风权限即可开始录音"
echo -e "\n${YELLOW}⚠️  注意事项:${NC}"
echo -e "  - 使用自签名证书，浏览器会显示安全警告（正常）"
echo -e "  - 首次访问需手动信任证书"
echo -e "  - 生产环境建议使用 Let's Encrypt 证书"
echo -e "\n${BLUE}查看日志:${NC}"
echo -e "  后端: tail -f logs/backend_https.log"
echo -e "  前端: tail -f logs/frontend_https.log"
echo -e "\n${BLUE}停止服务:${NC}"
echo -e "  ./stop_services.sh"
echo -e "  或手动: pkill -f 'uvicorn|vite'"
echo -e "${GREEN}=====================================${NC}\n"
