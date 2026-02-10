#!/bin/bash
# 重試機制的 Azure 部署腳本

set -e

RESOURCE_GROUP="a30335-smartfactory-aoi"
APP_NAME="voice2imgtest"
GITHUB_REPO="https://github.com/R300-AI/FY115_Voice2Image_digitalFrame.git"
BRANCH="main"

MAX_RETRIES=3
RETRY_DELAY=5

echo "=========================================="
echo "Azure GitHub 部署設定（帶重試機制）"
echo "=========================================="
echo ""

# 函數：帶重試的 az 命令
retry_command() {
    local cmd="$1"
    local description="$2"
    local retry=0
    
    while [ $retry -lt $MAX_RETRIES ]; do
        echo "嘗試 $((retry + 1))/$MAX_RETRIES: $description"
        
        if eval "$cmd"; then
            echo "✅ 成功"
            return 0
        else
            retry=$((retry + 1))
            if [ $retry -lt $MAX_RETRIES ]; then
                echo "⚠️  失敗，等待 ${RETRY_DELAY} 秒後重試..."
                sleep $RETRY_DELAY
            fi
        fi
    done
    
    echo "❌ 經過 $MAX_RETRIES 次嘗試後仍然失敗"
    return 1
}

# 檢查登入
echo "步驟 1: 檢查 Azure 登入..."
if ! az account show &>/dev/null; then
    echo "❌ 未登入"
    exit 1
fi
echo "✅ 已登入"
echo ""

# 設定 GitHub 部署來源（帶重試）
echo "步驟 2: 設定 GitHub 部署來源..."
CMD="az webapp deployment source config \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --repo-url $GITHUB_REPO \
  --branch $BRANCH \
  --manual-integration 2>&1"

if retry_command "$CMD" "設定 GitHub 部署來源"; then
    echo ""
    echo "步驟 3: 觸發同步..."
    
    SYNC_CMD="az webapp deployment source sync \
      --name $APP_NAME \
      --resource-group $RESOURCE_GROUP 2>&1"
    
    if retry_command "$SYNC_CMD" "觸發部署同步"; then
        echo ""
        echo "=========================================="
        echo "✅ 設定完成！"
        echo "=========================================="
        echo ""
        echo "訪問："
        echo "  https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/"
        echo ""
        echo "請等待 3-5 分鐘讓部署完成"
    else
        echo ""
        echo "⚠️  同步觸發失敗，但配置已完成"
        echo "請在 Azure Portal 手動觸發同步："
        echo "  Deployment Center → Sync 按鈕"
    fi
else
    echo ""
    echo "❌ 設定失敗"
    echo ""
    echo "建議使用 Azure Portal 設定："
    echo "  1. 訪問 https://portal.azure.com"
    echo "  2. 找到 voice2imgtest"
    echo "  3. Deployment Center → GitHub"
    exit 1
fi
