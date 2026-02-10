# 🚀 Azure 快速部署指南

## 📦 已建立的檔案

✅ **部署配置檔案：**
- `startup.sh` - Azure 啟動腳本
- `gunicorn_config.py` - Gunicorn 生產配置
- `.deployment` - Azure 部署配置
- `build_deploy.sh` - 本地建置腳本

✅ **文件：**
- `AZURE_DEPLOYMENT.md` - 完整部署指南
- `DEPLOYMENT_CHECKLIST.md` - 部署檢查清單

✅ **程式碼更新：**
- `app.py` - 已更新支援前端靜態檔案服務
- `requirements.txt` - 已加入 gunicorn 和 pydub
- `.gitignore` - 已更新

---

## ⚡ 三步驟快速部署

### Step 1: 本地建置
```bash
cd /media/r300/1T/A30335/voice2image/2026_V1
./build_deploy.sh
```

### Step 2: 提交到 GitHub
```bash
git add .
git commit -m "Ready for Azure deployment"
git push origin main
```

### Step 3: 部署到 Azure
```bash
# 設定變數（修改成你的名稱）
RESOURCE_GROUP="voice2image-rg"
APP_NAME="voice2image-app"
LOCATION="eastasia"

# 一鍵部署
az group create --name $RESOURCE_GROUP --location $LOCATION

az appservice plan create \
  --name voice2image-plan \
  --resource-group $RESOURCE_GROUP \
  --sku B2 \
  --is-linux

az webapp create \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --plan voice2image-plan \
  --runtime "PYTHON:3.11"

az webapp config set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --startup-file "startup.sh"

# 設定環境變數（替換成你的實際值）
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

# 從 GitHub 部署
az webapp deployment source config \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --repo-url https://github.com/R300-AI/FY115_Voice2Image_digitalFrame.git \
  --branch main \
  --manual-integration

# 查看應用程式 URL
echo "應用程式 URL: https://$APP_NAME.azurewebsites.net"
```

---

## 🔍 驗證部署

```bash
# 健康檢查
curl https://$APP_NAME.azurewebsites.net/health

# 查看即時日誌
az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP

# 開啟瀏覽器
echo "前端: https://$APP_NAME.azurewebsites.net"
echo "API 文件: https://$APP_NAME.azurewebsites.net/docs"
```

---

## 📋 重要事項

### ⚠️ 部署前必須做：
1. **執行建置腳本**：`./build_deploy.sh`
2. **設定環境變數**：替換上面的 `<你的_XXX>` 為實際值
3. **確認 GitHub 已推送**：最新程式碼必須在 GitHub 上

### 💰 費用估算
- **B2 Plan**: 約 3,000 台幣/月
  - 2 vCPU, 3.5GB RAM
  - 適合中小型應用

### 🔧 生產環境建議
1. 設定 **Application Insights** 監控
2. 設定 **自動擴展** 規則
3. 啟用 **備份** 功能
4. 限制 **CORS** 來源（設定 ALLOWED_ORIGINS）
5. 設定 **自訂網域** 和 SSL

---

## 📚 詳細文件

- 📖 完整部署指南：[AZURE_DEPLOYMENT.md](AZURE_DEPLOYMENT.md)
- ✅ 檢查清單：[DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md)

---

## 🐛 遇到問題？

### 應用程式無法啟動
```bash
# 查看日誌
az webapp log tail -n $APP_NAME -g $RESOURCE_GROUP
```

### 前端 404
```bash
# 確認建置已完成
ls -la static/frontend/index.html

# 重新建置
./build_deploy.sh
git add . && git commit -m "Rebuild frontend" && git push
```

### 記憶體不足
```bash
# 升級到更大的 Plan
az appservice plan update \
  --name voice2image-plan \
  --resource-group $RESOURCE_GROUP \
  --sku B3
```

---

## 🎉 部署完成後

訪問你的應用程式：
- 🌐 前端：`https://<APP_NAME>.azurewebsites.net`
- 📚 API 文件：`https://<APP_NAME>.azurewebsites.net/docs`
- ❤️ 健康檢查：`https://<APP_NAME>.azurewebsites.net/health`

記得更新 README.md 中的訪問網址！
