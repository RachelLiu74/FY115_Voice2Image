#!/bin/bash
# 優化的 ZIP 部署（排除測試圖片）

set -e

echo "=========================================="
echo "優化 ZIP 部署到 Azure App Service"
echo "=========================================="
echo ""

# 設定變數
RESOURCE_GROUP="a30335-smartfactory-aoi"
APP_NAME="voice2imgtest"
DEPLOY_DIR="/media/r300/1T/A30335/voice2image/2026_V1"

echo "資源設定："
echo "  資源群組: $RESOURCE_GROUP"
echo "  應用程式: $APP_NAME"
echo ""

# 檢查 Azure CLI 登入狀態
if ! az account show &>/dev/null; then
    echo "❌ 未登入 Azure CLI"
    exit 1
fi

echo "✅ 已登入 Azure"
echo ""

# 切換到專案目錄
cd "$DEPLOY_DIR"

# 建立臨時部署目錄
echo "步驟 1: 準備部署檔案（僅必要檔案）..."
TEMP_DIR=$(mktemp -d)
DEPLOY_ZIP="$TEMP_DIR/deploy.zip"

# 複製程式碼檔案
mkdir -p "$TEMP_DIR/deploy"
cp app.py startup.sh gunicorn_config.py requirements.txt runtime.txt .deployment \
   stt_service.py image_service.py cleanup_service.py metadata_service.py \
   "$TEMP_DIR/deploy/"

# 複製前端靜態檔案
mkdir -p "$TEMP_DIR/deploy/static/frontend"
cp -r static/frontend/* "$TEMP_DIR/deploy/static/frontend/"

# 建立空目錄（用於存放生成的圖片）
mkdir -p "$TEMP_DIR/deploy/static/generated"
mkdir -p "$TEMP_DIR/deploy/static/metadata"
mkdir -p "$TEMP_DIR/deploy/logs"

# 建立 .gitkeep 確保目錄不會被忽略
touch "$TEMP_DIR/deploy/static/generated/.gitkeep"
touch "$TEMP_DIR/deploy/static/metadata/.gitkeep"
touch "$TEMP_DIR/deploy/logs/.gitkeep"

echo "✅ 檔案已準備完成"
echo ""

# 建立 ZIP 檔案
echo "步驟 2: 建立部署套件..."
cd "$TEMP_DIR/deploy"
zip -r "$DEPLOY_ZIP" . -q

DEPLOY_SIZE=$(du -h "$DEPLOY_ZIP" | cut -f1)
echo "✅ 部署套件已建立"
echo "   套件大小: $DEPLOY_SIZE"
echo ""

# 上傳並部署
echo "步驟 3: 上傳到 Azure..."
echo "這可能需要 2-3 分鐘，請稍候..."
echo ""

az webapp deploy \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --src-path "$DEPLOY_ZIP" \
  --type zip \
  --async false

DEPLOY_STATUS=$?

# 清理臨時檔案
rm -rf "$TEMP_DIR"

if [ $DEPLOY_STATUS -eq 0 ]; then
    echo ""
    echo "✅ 部署成功！"
    echo ""
    
    # 重啟應用程式
    echo "步驟 4: 重啟應用程式..."
    az webapp restart \
      --name "$APP_NAME" \
      --resource-group "$RESOURCE_GROUP" \
      --output none
    
    echo "✅ 應用程式已重啟"
    echo ""
    
    # 取得 URL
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
    echo "  API: https://$APP_URL/docs"
    echo "  健康: https://$APP_URL/health"
    echo ""
    echo "下一步："
    echo "  1. 等待 1-2 分鐘讓應用程式完全啟動"
    echo "  2. 訪問上方 URL 測試應用程式"
    echo "  3. 查看日誌:"
    echo "     az webapp log tail -n $APP_NAME -g $RESOURCE_GROUP"
    echo ""
else
    echo ""
    echo "❌ 部署失敗 (錯誤碼: $DEPLOY_STATUS)"
    echo ""
    echo "請嘗試："
    echo "  1. 查看部署日誌:"
    echo "     az webapp log tail -n $APP_NAME -g $RESOURCE_GROUP"
    echo ""
    echo "  2. 或在 Azure Portal 查看:"
    echo "     Web App → Deployment Center → Logs"
    echo ""
    exit 1
fi
