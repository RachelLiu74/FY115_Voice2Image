#!/bin/bash
# 修復 apt 套件管理系統錯誤

echo "=========================================="
echo "修復 APT 套件管理系統"
echo "=========================================="
echo ""

echo "步驟 1: 修復損壞的套件..."
sudo dpkg --configure -a

echo ""
echo "步驟 2: 修復依賴關係..."
sudo apt-get -f install

echo ""
echo "步驟 3: 清理無用的套件..."
sudo apt-get autoremove -y

echo ""
echo "步驟 4: 清理套件緩存..."
sudo apt-get clean

echo ""
echo "步驟 5: 更新套件列表..."
sudo apt-get update

echo ""
echo "=========================================="
echo "✅ 修復完成！"
echo "=========================================="
echo ""
echo "現在可以繼續安裝 Azure CLI"
