#!/bin/bash
# Azure CLI 登入腳本

echo "=========================================="
echo "Azure CLI 登入"
echo "=========================================="
echo ""

# 檢查 Azure CLI 是否已安裝
if ! command -v az &> /dev/null; then
    echo "❌ Azure CLI 未安裝"
    echo ""
    echo "請先安裝 Azure CLI："
    echo "  curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash"
    exit 1
fi

echo "✅ Azure CLI 已安裝"
echo ""

# 使用設備代碼登入（適合遠端或無瀏覽器環境）
echo "開始登入流程..."
echo "請按照以下步驟操作："
echo ""
echo "1. 會顯示一個代碼"
echo "2. 打開瀏覽器訪問 https://microsoft.com/devicelogin"
echo "3. 輸入顯示的代碼"
echo "4. 使用您的 Azure 帳號登入"
echo ""
echo "正在啟動登入..."
echo "=========================================="
echo ""

az login --use-device-code

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✅ 登入成功！"
    echo "=========================================="
    echo ""
    echo "目前帳號資訊："
    az account show --output table
    echo ""
    echo "可用的訂閱："
    az account list --output table
else
    echo ""
    echo "❌ 登入失敗"
    exit 1
fi
