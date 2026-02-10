#!/bin/bash
# 使用 ZIP 部署方式（不需要 GitHub 授權）

set -e

echo "=========================================="
echo "使用 ZIP 部署到 Azure App Service"
echo "=========================================="
echo ""

# 設定變數
RESOURCE_GROUP="a30335-smartfactory-aoi"
APP_NAME="voice2imgtest"
DEPLOY_DIR="/media/r300/1T/A30335/voice2image/2026_V1"

echo "資源設定："
echo "  資源群組: $RESOURCE_GROUP"
echo "  應用程式: $APP_NAME"
echo "  部署目錄: $DEPLOY_DIR"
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
    echo "❌ Web App '$APP_NAME' 不存在"
    exit 1
fi
echo "✅ Web App 存在"
echo ""

# 切換到專案目錄
cd "$DEPLOY_DIR"

# 建立部署檔案列表（排除不需要的檔案）
echo "步驟 3: 準備部署檔案..."
echo "建立 .deployment 檔案..."

# 確保必要的檔案存在
if [ ! -f "startup.sh" ]; then
    echo "❌ startup.sh 不存在"
    exit 1
fi

if [ ! -f "requirements.txt" ]; then
    echo "❌ requirements.txt 不存在"
    exit 1
fi

if [ ! -d "static/frontend" ]; then
    echo "❌ static/frontend 目錄不存在"
    echo "請先執行: ./build_deploy.sh"
    exit 1
fi

echo "✅ 必要檔案已確認"
echo ""

# 建立臨時部署目錄
echo "步驟 4: 建立部署套件..."
TEMP_DIR=$(mktemp -d)
DEPLOY_ZIP="$TEMP_DIR/deploy.zip"

# 複製必要的檔案到臨時目錄
mkdir -p "$TEMP_DIR/deploy"
cp -r app.py startup.sh gunicorn_config.py requirements.txt \
      stt_service.py image_service.py cleanup_service.py metadata_service.py \
      static .deployment runtime.txt \
      "$TEMP_DIR/deploy/" 2>/dev/null || true

# 建立 ZIP 檔案
cd "$TEMP_DIR/deploy"
zip -r "$DEPLOY_ZIP" . -x "*.git*" -x "*__pycache__*" -x "*.pyc" -x "*node_modules*" -x "*.log"

echo "✅ 部署套件已建立: $DEPLOY_ZIP"
echo "套件大小: $(du -h $DEPLOY_ZIP | cut -f1)"
echo ""

# 設定啟動命令
echo "步驟 5: 設定啟動命令..."
az webapp config set \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --startup-file "startup.sh" \
  --output none

echo "✅ 啟動命令已設定"
echo ""

# 部署 ZIP 檔案
echo "步驟 6: 上傳並部署應用程式..."
echo "這可能需要 2-3 分鐘..."
az webapp deploy \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --src-path "$DEPLOY_ZIP" \
  --type zip \
  --async false

if [ $? -eq 0 ]; then
    echo "✅ 部署成功"
else
    echo "❌ 部署失敗"
    rm -rf "$TEMP_DIR"
    exit 1
fi
echo ""

# 清理臨時檔案
rm -rf "$TEMP_DIR"

# 重啟應用程式
echo "步驟 7: 重啟應用程式..."
az webapp restart \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --output none

echo "✅ 應用程式已重啟"
echo ""

# 取得應用程式 URL
APP_URL=$(az webapp show \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --query defaultHostName \
  --output tsv)

echo "=========================================="
echo "✅ 部署完成！"
echo "=========================================="
echo ""
echo "應用程式資訊："
echo "  URL: https://$APP_URL"
echo "  前端: https://$APP_URL/"
echo "  API 文件: https://$APP_URL/docs"
echo "  健康檢查: https://$APP_URL/health"
echo ""
echo "後續步驟："
echo "  1. 等待 1-2 分鐘讓應用程式啟動"
echo "  2. 訪問 https://$APP_URL 確認部署成功"
echo "  3. 查看即時日誌："
echo "     az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP"
echo ""
