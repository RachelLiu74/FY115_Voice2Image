#!/bin/bash
# 停止所有服务

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}停止所有服务...${NC}"

# 停止后端
if pkill -f "uvicorn app:app" 2>/dev/null; then
    echo -e "${GREEN}✓ 后端服务已停止${NC}"
else
    echo -e "${YELLOW}  后端未运行${NC}"
fi

# 停止前端
if pkill -f "vite" 2>/dev/null; then
    echo -e "${GREEN}✓ 前端服务已停止${NC}"
else
    echo -e "${YELLOW}  前端未运行${NC}"
fi

echo -e "${GREEN}所有服务已停止${NC}"
