# 部署問題診斷與解決方案

## 🔍 問題診斷

### 發現的問題：
```
/opt/startup/startup.sh: 23: startup.sh: not found
Could not find virtual environment directory /home/site/wwwroot/antenv
```

**原因：**
1. ZIP 部署方式沒有正確設定建置環境
2. Azure 無法找到或執行 startup.sh
3. Python 虛擬環境未正確建立

---

## ✅ 推薦解決方案：使用 Azure Portal 的 GitHub 部署

這是**最可靠且自動化**的方式！

### 📋 步驟（5 分鐘完成）

#### 1️⃣ 登入 Azure Portal
訪問：https://portal.azure.com

#### 2️⃣ 找到您的 Web App
- 搜尋：`voice2imgtest`
- 或進入資源群組：`a30335-smartfactory-aoi`

#### 3️⃣ 設定 Deployment Center
1. 左側選單點擊 **「Deployment Center」**（部署中心）
2. 在 **「Settings」** 標籤中
3. 選擇 **Source（來源）**: `GitHub`
4. 點擊 **「Authorize」** 授權 GitHub（如果還沒授權）
5. 選擇：
   - **Organization**: `R300-AI`
   - **Repository**: `FY115_Voice2Image_digitalFrame`
   - **Branch**: `main`
6. 點擊 **「Save」** 儲存

#### 4️⃣ 等待自動部署
- 儲存後會自動觸發部署
- 在 **「Logs」** 標籤查看進度
- 約 3-5 分鐘完成

#### 5️⃣ 驗證部署
訪問：https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/

---

## 🎯 為什麼推薦 Azure Portal 方式？

✅ **自動建置**：Azure 會自動執行 `pip install -r requirements.txt`  
✅ **正確設定**：自動配置 Python 環境和啟動命令  
✅ **持續部署**：每次 push 到 GitHub 就自動部署  
✅ **可靠性高**：Azure 官方推薦的方式  
✅ **易於管理**：在 Portal 中可視化管理部署

---

## 🛠️ 替代方案：修復 ZIP 部署

如果您堅持使用 ZIP 部署，需要：

### 1. 修改啟動命令配置
```bash
# 在 Azure Portal 或使用 CLI
az webapp config set \
  --name voice2imgtest \
  --resource-group a30335-smartfactory-aoi \
  --startup-file "/home/site/wwwroot/startup.sh"
```

### 2. 確保 startup.sh 有執行權限
```bash
# 在部署前
chmod +x startup.sh
git add startup.sh
git commit -m "Add execute permission to startup.sh"
git push
```

### 3. 使用 Azure 的自動建置
在 `.deployment` 檔案中確保：
```
[config]
SCM_DO_BUILD_DURING_DEPLOYMENT=true
```

---

## 🚀 立即行動：使用 Portal 設定

**最快且最可靠的方式：**

1. 打開瀏覽器訪問 https://portal.azure.com
2. 找到 `voice2imgtest` Web App
3. 進入 Deployment Center
4. 選擇 GitHub 並授權
5. 選擇 Repository: `R300-AI/FY115_Voice2Image_digitalFrame`
6. 儲存並等待部署完成

**5 分鐘後就可以使用！**

---

## 📊 部署後確認清單

- [ ] Deployment Center → Logs 顯示成功
- [ ] 前端可訪問：https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/
- [ ] API 可訪問：https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/docs
- [ ] 健康檢查通過：https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/health
- [ ] 可以錄音並生成圖片

---

## 💡 需要協助？

如果在 Azure Portal 設定時遇到問題：
1. 確保您的 Microsoft 帳號有權訪問該訂閱
2. 確保 GitHub 帳號有權訪問該 Repository
3. 查看 Deployment Center 的錯誤訊息

---

**建議：立即使用 Azure Portal 設定 GitHub 部署！** 這是最簡單、最可靠的方式。
