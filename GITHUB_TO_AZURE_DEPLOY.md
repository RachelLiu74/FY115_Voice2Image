# GitHub 部署到 Azure 完整指南

## 🎯 目標
將 GitHub Repository 自動部署到 Azure App Service

**應用程式名稱:** voice2imgtest  
**資源群組:** a30335-smartfactory-aoi  
**GitHub Repo:** https://github.com/R300-AI/FY115_Voice2Image_digitalFrame.git  
**分支:** main

---

## 方法 1: 使用 Azure Portal（推薦，最簡單）

### 步驟 1: 登入 Azure Portal
1. 訪問 https://portal.azure.com
2. 登入您的帳號

### 步驟 2: 找到您的 Web App
1. 搜尋 "voice2imgtest" 或進入資源群組 "a30335-smartfactory-aoi"
2. 點擊 Web App: **voice2imgtest**

### 步驟 3: 設定 Deployment Center
1. 在左側選單找到 **「Deployment Center」**（部署中心）
2. 點擊 **「Settings」** 標籤
3. 選擇來源: **「GitHub」**
4. 點擊 **「Authorize」** 授權 GitHub（如果還沒授權）
5. 設定：
   - **Organization:** R300-AI
   - **Repository:** FY115_Voice2Image_digitalFrame
   - **Branch:** main
6. 點擊 **「Save」** 儲存

### 步驟 4: 觸發部署
1. 儲存後會自動開始部署
2. 或點擊 **「Sync」** 按鈕手動觸發
3. 在 **「Logs」** 標籤查看部署進度

### 步驟 5: 等待部署完成
- ⏱️ 首次部署約需 3-5 分鐘
- 📊 在 Logs 中可以看到：
  - 下載代碼
  - 安裝 Python 依賴
  - 執行建置
  - 啟動應用程式

### 步驟 6: 驗證部署
訪問以下網址確認：
- 🏠 前端: https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/
- 📚 API: https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/docs
- ❤️ 健康: https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/health

---

## 方法 2: 使用 Azure CLI（進階）

### 前置條件
需要在正確的 bash 終端執行（不是 Python 環境）

### 步驟 1: 登入 Azure CLI
```bash
az login
```

### 步驟 2: 執行部署設定腳本
```bash
cd /media/r300/1T/A30335/voice2image/2026_V1
bash setup_azure_github_deploy.sh
```

### 步驟 3: 查看部署日誌
```bash
az webapp log tail \
  --name voice2imgtest \
  --resource-group a30335-smartfactory-aoi
```

---

## 方法 3: 手動 Azure CLI 命令

如果腳本無法執行，可以逐步執行以下命令：

```bash
# 1. 設定變數
RESOURCE_GROUP="a30335-smartfactory-aoi"
APP_NAME="voice2imgtest"
GITHUB_REPO="https://github.com/R300-AI/FY115_Voice2Image_digitalFrame.git"
BRANCH="main"

# 2. 設定 GitHub 部署來源
az webapp deployment source config \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --repo-url $GITHUB_REPO \
  --branch $BRANCH \
  --manual-integration

# 3. 設定啟動命令
az webapp config set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --startup-file "startup.sh"

# 4. 觸發部署同步
az webapp deployment source sync \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP

# 5. 查看部署狀態
az webapp deployment list \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --output table
```

---

## 🔍 部署後檢查清單

### 1. 檢查部署狀態
- [ ] Azure Portal → Deployment Center → Logs 顯示成功
- [ ] 沒有紅色錯誤訊息

### 2. 檢查應用程式狀態
- [ ] Azure Portal → Overview 顯示 "Running"
- [ ] URL 可以訪問

### 3. 測試端點
- [ ] https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/ (前端)
- [ ] https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/docs (API)
- [ ] https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/health (健康檢查)

### 4. 測試功能
- [ ] 前端 UI 正常顯示
- [ ] 可以錄音或上傳音檔
- [ ] 語音轉文字功能正常
- [ ] 圖片生成功能正常
- [ ] 圖片可以下載

---

## 🐛 常見問題排查

### 問題 1: 部署失敗 - "No module named 'xxx'"
**原因:** Python 依賴未正確安裝  
**解決:**
1. 確認 `requirements.txt` 包含所有依賴
2. 檢查 `.deployment` 檔案中 `SCM_DO_BUILD_DURING_DEPLOYMENT=true`
3. 重新觸發部署

### 問題 2: 應用程式無法啟動 - 502 Bad Gateway
**原因:** 啟動腳本錯誤或環境變數缺失  
**解決:**
1. 檢查 Log Stream: Azure Portal → Log Stream
2. 確認所有環境變數已設定
3. 確認 `startup.sh` 有執行權限（已在 Git 中設定）

### 問題 3: 前端顯示空白或 404
**原因:** 前端建置檔案未包含在部署中  
**解決:**
1. 確認本地有執行 `./build_deploy.sh`
2. 確認 `static/frontend/` 目錄已提交到 Git
3. 重新推送並部署

### 問題 4: GitHub 授權失敗
**原因:** 沒有 GitHub 存取權限  
**解決:**
1. 在 Azure Portal 重新授權 GitHub
2. 確認 GitHub 帳號有存取 Repository 的權限

---

## 📊 查看即時日誌

### 在 Azure Portal
1. Web App → **Log Stream**
2. 或 → **Deployment Center** → **Logs**

### 使用 Azure CLI
```bash
# 即時日誌
az webapp log tail \
  --name voice2imgtest \
  --resource-group a30335-smartfactory-aoi

# 下載日誌
az webapp log download \
  --name voice2imgtest \
  --resource-group a30335-smartfactory-aoi \
  --log-file app_logs.zip
```

---

## 🔄 未來的更新部署

設定完成後，每次您推送到 GitHub main 分支時，Azure 會自動部署！

```bash
# 本地開發完成後
git add .
git commit -m "Update feature"
git push origin main

# Azure 會自動：
# 1. 檢測到 GitHub 推送
# 2. 拉取最新代碼
# 3. 執行建置
# 4. 重啟應用程式
```

**手動觸發重新部署:**
- Azure Portal → Deployment Center → 點擊 **Sync** 按鈕

---

## ✅ 建議：建立快速部署流程

### 本地更新後的完整流程
```bash
# 1. 確保前端已建置
cd /media/r300/1T/A30335/voice2image/2026_V1
./build_deploy.sh

# 2. 提交變更
git add .
git commit -m "Your update message"
git push origin main

# 3. 在 Azure Portal 觸發同步（或等待自動部署）
# 4. 等待 2-3 分鐘
# 5. 測試應用程式
```

---

**立即開始:** 請使用 **方法 1（Azure Portal）** 最簡單快速！
