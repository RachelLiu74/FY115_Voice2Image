#!/bin/bash
# Azure GitHub 部署設定腳本

set -e

echo "=========================================="
echo "設定 GitHub 自動部署到 Azure App Service"
echo "=========================================="
echo ""

# 設定變數
RESOURCE_GROUP="a30335-smartfactory-aoi"
APP_NAME="voice2imgtest"
GITHUB_REPO="https://github.com/R300-AI/FY115_Voice2Image_digitalFrame.git"
BRANCH="main"

echo "資源設定："
echo "  資源群組: $RESOURCE_GROUP"
echo "  應用程式: $APP_NAME"
echo "  GitHub Repo: $GITHUB_REPO"
echo "  分支: $BRANCH"
echo ""

# 檢查 Azure CLI 登入狀態
echo "步驟 1: 檢查 Azure CLI 登入狀態..."
if ! az account show &>/dev/null; then
    echo "❌ 未登入 Azure CLI"
    echo "請執行: az login"
    exit 1
fi

ACCOUNT_NAME=$(az account show --query name -o tsv)
echo "✅ 已登入 Azure: $ACCOUNT_NAME"
echo ""

# 檢查 Web App 是否存在
echo "步驟 2: 檢查 Web App 是否存在..."
if ! az webapp show --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" &>/dev/null; then
    echo "❌ Web App '$APP_NAME' 不存在於資源群組 '$RESOURCE_GROUP'"
    echo "請先在 Azure Portal 建立 Web App"
    exit 1
fi
echo "✅ Web App 存在"
echo ""

# 設定部署來源為 GitHub (手動整合)
echo "步驟 3: 設定 GitHub 部署來源..."
az webapp deployment source config \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --repo-url "$GITHUB_REPO" \
  --branch "$BRANCH" \
  --manual-integration

if [ $? -eq 0 ]; then
    echo "✅ GitHub 部署來源設定成功"
else
    echo "❌ 設定失敗"
    exit 1
fi
echo ""

# 設定啟動命令
echo "步驟 4: 設定啟動命令..."
az webapp config set \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --startup-file "startup.sh"

if [ $? -eq 0 ]; then
    echo "✅ 啟動命令設定成功"
else
    echo "⚠️  啟動命令設定失敗（可能已設定）"
fi
echo ""

# 觸發同步部署
echo "步驟 5: 觸發部署同步..."
az webapp deployment source sync \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP"

if [ $? -eq 0 ]; then
    echo "✅ 部署已觸發"
else
    echo "⚠️  部署觸發失敗（可能正在進行中）"
fi
echo ""

# 取得應用程式 URL
APP_URL=$(az webapp show \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --query defaultHostName \
  --output tsv)

echo "=========================================="
echo "✅ 設定完成！"
echo "=========================================="
echo ""
echo "應用程式資訊："
echo "  URL: https://$APP_URL"
echo "  前端: https://$APP_URL/"
echo "  API 文件: https://$APP_URL/docs"
echo "  健康檢查: https://$APP_URL/health"
echo ""
echo "後續步驟："
echo "  1. 等待 3-5 分鐘讓應用程式完成部署"
echo "  2. 訪問 https://$APP_URL 確認部署成功"
echo "  3. 在 Azure Portal 查看部署日誌："
echo "     Web App → Deployment Center → Logs"
echo "  4. 查看即時日誌："
echo "     az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP"
echo ""
