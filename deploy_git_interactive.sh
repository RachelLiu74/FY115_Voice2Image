#!/bin/bash
# 互動式 Git 部署腳本

echo "=========================================="
echo "Azure Local Git 部署"
echo "=========================================="
echo ""

cd /media/r300/1T/A30335/voice2image/2026_V1

echo "步驟 1: 獲取部署憑證..."
echo ""
echo "請記下以下憑證："
echo "-----------------------------------"
az webapp deployment list-publishing-profiles \
  --name voice2imgtest \
  --resource-group a30335-smartfactory-aoi \
  --query "[?publishMethod=='MSDeploy'].{userName:userName, userPWD:userPWD}" \
  -o table

echo ""
echo "-----------------------------------"
echo ""

echo "步驟 2: 設定 Git 遠端..."
git remote remove azure 2>/dev/null || true
git remote add azure https://voice2imgtest-cse8a2bhd5a9ckfw.scm.centralus-01.azurewebsites.net/voice2imgtest.git
echo "✅ Git 遠端已設定"
echo ""

echo "步驟 3: 準備推送..."
echo ""
echo "即將執行: git push azure main:master"
echo ""
echo "⚠️  推送時會要求輸入憑證："
echo "   - Username: 上方顯示的 userName（包含 $ 符號）"
echo "   - Password: 上方顯示的 userPWD"
echo ""
read -p "按 Enter 繼續推送..."

echo ""
echo "推送中（可能需要 2-3 分鐘）..."
echo ""

git push azure main:master

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✅ 部署成功！"
    echo "=========================================="
    echo ""
    echo "訪問應用程式："
    echo "  https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/"
    echo ""
else
    echo ""
    echo "❌ 部署失敗"
    echo ""
    echo "請檢查："
    echo "  1. 憑證是否正確（用戶名包含 $ 符號）"
    echo "  2. 網路連線是否正常"
    echo "  3. 查看詳細日誌："
    echo "     az webapp log tail -n voice2imgtest -g a30335-smartfactory-aoi"
fi
