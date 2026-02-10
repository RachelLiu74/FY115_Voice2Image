#!/bin/bash
# Local Git 部署到 Azure（不需要 GitHub OAuth）

set -e

echo "=========================================="
echo "使用 Local Git 部署到 Azure"
echo "=========================================="
echo ""

RESOURCE_GROUP="a30335-smartfactory-aoi"
APP_NAME="voice2imgtest"
DEPLOY_DIR="/media/r300/1T/A30335/voice2image/2026_V1"

cd "$DEPLOY_DIR"

echo "步驟 1: 獲取 Azure Git 遠端 URL..."
AZURE_GIT_URL=$(az webapp deployment source config-local-git \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --query url -o tsv)

if [ -z "$AZURE_GIT_URL" ]; then
    echo "❌ 無法獲取 Git URL"
    exit 1
fi

echo "✅ Git URL: $AZURE_GIT_URL"
echo ""

echo "步驟 2: 獲取部署憑證..."
CREDENTIALS=$(az webapp deployment list-publishing-credentials \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --query "[publishingUserName, publishingPassword]" -o tsv)

USERNAME=$(echo "$CREDENTIALS" | head -1)
PASSWORD=$(echo "$CREDENTIALS" | tail -1)

# 建立帶憑證的 Git URL
AZURE_GIT_URL_WITH_CREDS="https://${USERNAME}:${PASSWORD}@voice2imgtest-cse8a2bhd5a9ckfw.scm.centralus-01.azurewebsites.net/voice2imgtest.git"

echo "✅ 憑證已獲取"
echo ""

echo "步驟 3: 設定 Azure Git 遠端..."
# 移除舊的 azure 遠端（如果存在）
git remote remove azure 2>/dev/null || true

# 添加新的 azure 遠端
git remote add azure "$AZURE_GIT_URL_WITH_CREDS"

echo "✅ Azure Git 遠端已設定"
echo ""

echo "步驟 4: 確認當前分支..."
CURRENT_BRANCH=$(git branch --show-current)
echo "當前分支: $CURRENT_BRANCH"
echo ""

echo "步驟 5: 推送到 Azure..."
echo "這可能需要 2-3 分鐘..."
echo ""

git push azure $CURRENT_BRANCH:master --force

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✅ 部署成功！"
    echo "=========================================="
    echo ""
    echo "應用程式資訊："
    echo "  URL: https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/"
    echo "  前端: https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/"
    echo "  API: https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/docs"
    echo ""
    echo "下一步："
    echo "  1. 等待 1-2 分鐘讓應用程式啟動"
    echo "  2. 訪問上方 URL 測試"
    echo "  3. 查看日誌:"
    echo "     az webapp log tail -n $APP_NAME -g $RESOURCE_GROUP"
    echo ""
    echo "未來更新："
    echo "  只需執行: git push azure main:master"
else
    echo ""
    echo "❌ 部署失敗"
    exit 1
fi
