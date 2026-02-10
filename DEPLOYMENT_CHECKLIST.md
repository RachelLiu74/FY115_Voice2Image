# Azure 部署檢查清單

## ✅ 部署前檢查

### 1. 本地測試
- [ ] 前端可以正常建置：`cd frontend && npm run build`
- [ ] 後端可以正常啟動：`python app.py`
- [ ] API 端點測試通過：`curl http://localhost:5050/health`
- [ ] 語音轉文字功能正常
- [ ] 圖片生成功能正常

### 2. 環境變數準備
- [ ] AZURE_STT_ENDPOINT
- [ ] AZURE_STT_API_KEY
- [ ] AZURE_STT_MODEL
- [ ] AZURE_IMAGE_ENDPOINT
- [ ] AZURE_IMAGE_API_KEY
- [ ] STATIC_DIR (預設: static/generated)
- [ ] CLEANUP_DAYS (預設: 30)
- [ ] PORT (預設: 8000)
- [ ] ALLOWED_ORIGINS (生產環境設定實際網域)

### 3. 檔案檢查
- [ ] `startup.sh` 已建立且有執行權限
- [ ] `gunicorn_config.py` 已建立
- [ ] `requirements.txt` 包含所有依賴（含 gunicorn）
- [ ] `.gitignore` 已更新
- [ ] `AZURE_DEPLOYMENT.md` 已閱讀

### 4. 程式碼調整
- [ ] `app.py` 已更新支援前端靜態檔案服務
- [ ] CORS 設定適當（生產環境應限制來源）
- [ ] 敏感資訊已移除（API keys 等）
- [ ] 日誌設定適當

### 5. Git 提交
- [ ] 所有變更已提交
- [ ] 已推送到 GitHub
- [ ] Repository 是 public 或已設定部署權限

---

## 🚀 部署步驟

### Step 1: 建置前端
```bash
cd /media/r300/1T/A30335/voice2image/2026_V1
chmod +x build_deploy.sh
./build_deploy.sh
```

### Step 2: 提交到 Git
```bash
git add .
git commit -m "Add Azure deployment configuration"
git push origin main
```

### Step 3: 建立 Azure 資源
```bash
# 設定變數
RESOURCE_GROUP="voice2image-rg"
LOCATION="eastasia"
APP_NAME="voice2image-app"
PLAN_NAME="voice2image-plan"

# 建立資源群組
az group create --name $RESOURCE_GROUP --location $LOCATION

# 建立 App Service Plan
az appservice plan create \
  --name $PLAN_NAME \
  --resource-group $RESOURCE_GROUP \
  --sku B2 \
  --is-linux

# 建立 Web App
az webapp create \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --plan $PLAN_NAME \
  --runtime "PYTHON:3.11"

# 設定啟動命令
az webapp config set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --startup-file "startup.sh"
```

### Step 4: 設定環境變數
```bash
az webapp config appsettings set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --settings \
    AZURE_STT_ENDPOINT="<你的_STT_ENDPOINT>" \
    AZURE_STT_API_KEY="<你的_STT_KEY>" \
    AZURE_STT_MODEL="gpt-4o-transcribe-diarize-a30335" \
    AZURE_IMAGE_ENDPOINT="<你的_IMAGE_ENDPOINT>" \
    AZURE_IMAGE_API_KEY="<你的_IMAGE_KEY>" \
    STATIC_DIR="static/generated" \
    CLEANUP_DAYS="30" \
    PORT="8000" \
    PYTHONUNBUFFERED="1"
```

### Step 5: 部署程式碼
```bash
# 方法 1: 從 GitHub 部署
az webapp deployment source config \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --repo-url https://github.com/R300-AI/FY115_Voice2Image_digitalFrame.git \
  --branch main \
  --manual-integration

# 方法 2: 本地部署
cd /media/r300/1T/A30335/voice2image/2026_V1
az webapp up \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --runtime "PYTHON:3.11"
```

### Step 6: 驗證部署
```bash
# 取得應用程式 URL
APP_URL=$(az webapp show \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --query defaultHostName \
  --output tsv)

echo "Application URL: https://$APP_URL"

# 測試健康檢查
curl https://$APP_URL/health

# 查看日誌
az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP
```

---

## 🔍 部署後檢查

- [ ] 健康檢查通過：`https://your-app.azurewebsites.net/health`
- [ ] 前端頁面載入正常：`https://your-app.azurewebsites.net/`
- [ ] API 文件可訪問：`https://your-app.azurewebsites.net/docs`
- [ ] 可以錄音/上傳音檔
- [ ] 語音轉文字功能正常
- [ ] 圖片生成功能正常
- [ ] 圖片可以正常下載
- [ ] 日誌正常輸出
- [ ] 沒有 CORS 錯誤
- [ ] HTTPS 正常運作

---

## 🐛 常見問題

### 1. 應用程式無法啟動
**檢查項目：**
- startup.sh 是否有執行權限
- Python 版本是否正確 (3.11)
- 環境變數是否都已設定
- 查看日誌：`az webapp log tail -n $APP_NAME -g $RESOURCE_GROUP`

### 2. 前端 404 錯誤
**解決方案：**
- 確認已執行 `build_deploy.sh`
- 確認 `static/frontend/index.html` 存在
- 確認 `app.py` 已更新支援前端路由

### 3. API 502 錯誤
**解決方案：**
- 檢查 gunicorn timeout 設定
- 增加 worker 數量
- 升級 App Service Plan (B2 或以上)

### 4. CORS 錯誤
**解決方案：**
- 設定 ALLOWED_ORIGINS 環境變數
- 確認前端請求的網域在允許清單中

### 5. 記憶體不足
**解決方案：**
```bash
# 升級到 B2
az appservice plan update \
  --name $PLAN_NAME \
  --resource-group $RESOURCE_GROUP \
  --sku B2
```

---

## 📊 監控設定

### Application Insights
```bash
# 建立
az monitor app-insights component create \
  --app $APP_NAME-insights \
  --location $LOCATION \
  --resource-group $RESOURCE_GROUP

# 取得 Instrumentation Key
INSTRUMENTATION_KEY=$(az monitor app-insights component show \
  --app $APP_NAME-insights \
  --resource-group $RESOURCE_GROUP \
  --query instrumentationKey -o tsv)

# 設定到 Web App
az webapp config appsettings set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --settings APPINSIGHTS_INSTRUMENTATIONKEY=$INSTRUMENTATION_KEY
```

---

## 📝 備註

- 建議使用 B2 或以上的 App Service Plan
- 定期檢查應用程式日誌
- 設定自動備份
- 監控 API 使用量和費用
- 定期更新依賴套件

---

**部署完成後，記得更新 README.md 中的訪問網址！**
