#!/bin/bash
# 安裝 Azure CLI 腳本

set -e

echo "=========================================="
echo "Azure CLI 安裝程式"
echo "=========================================="
echo ""

# 檢查是否已安裝
if command -v az &> /dev/null; then
    echo "✅ Azure CLI 已安裝"
    az version
    exit 0
fi

echo "開始安裝 Azure CLI..."
echo ""

# 更新套件列表
echo "步驟 1: 更新套件列表..."
sudo apt-get update

# 安裝必要的依賴
echo ""
echo "步驟 2: 安裝必要的依賴..."
sudo apt-get install -y ca-certificates curl apt-transport-https lsb-release gnupg

# 下載並安裝 Microsoft 簽名金鑰
echo ""
echo "步驟 3: 安裝 Microsoft 簽名金鑰..."
sudo mkdir -p /etc/apt/keyrings
curl -sLS https://packages.microsoft.com/keys/microsoft.asc | \
    gpg --dearmor | \
    sudo tee /etc/apt/keyrings/microsoft.gpg > /dev/null
sudo chmod go+r /etc/apt/keyrings/microsoft.gpg

# 加入 Azure CLI 軟體來源
echo ""
echo "步驟 4: 加入 Azure CLI 軟體來源..."
AZ_REPO=$(lsb_release -cs)
echo "Types: deb
URIs: https://packages.microsoft.com/repos/azure-cli/
Suites: ${AZ_REPO}
Components: main
Architectures: $(dpkg --print-architecture)
Signed-by: /etc/apt/keyrings/microsoft.gpg" | \
    sudo tee /etc/apt/sources.list.d/azure-cli.sources

# 更新套件資訊
echo ""
echo "步驟 5: 更新套件資訊..."
sudo apt-get update

# 安裝 Azure CLI
echo ""
echo "步驟 6: 安裝 Azure CLI..."
sudo apt-get install -y azure-cli

# 驗證安裝
echo ""
echo "=========================================="
echo "✅ 安裝完成！"
echo "=========================================="
echo ""
echo "Azure CLI 版本："
az version

echo ""
echo "下一步："
echo "  1. 執行登入: az login"
echo "  2. 或執行: bash azure_login.sh"
