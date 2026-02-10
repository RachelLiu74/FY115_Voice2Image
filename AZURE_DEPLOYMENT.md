# Azure Web App Service 部署指南

## 📋 前置準備

### 1. Azure 帳號與資源
- Azure 訂閱帳號
- Azure CLI 安裝完成
- 已登入 Azure CLI: `az login`

### 2. 本地環境
- Python 3.11+
- Node.js 18+
- Git

---

## 🚀 部署步驟

### Step 1: 建置應用程式

```bash
# 在專案根目錄執行
cd /media/r300/1T/A30335/voice2image/2026_V1

# 執行建置腳本
chmod +x build_deploy.sh
./build_deploy.sh
```

這個腳本會：
- 建置 React 前端（npm run build）
- 複製前端靜態檔案到 backend/static/frontend/
- 設定必要的權限

### Step 2: 建立 Azure Web App

#### 方法 A: 使用 Azure CLI（推薦）

```bash
# 1. 設定變數
RESOURCE_GROUP="voice2image-rg"
LOCATION="eastasia"
APP_NAME="voice2image-app"
PLAN_NAME="voice2image-plan"

# 2. 建立資源群組
az group create \
  --name $RESOURCE_GROUP \
  --location $LOCATION

# 3. 建立 App Service Plan
az appservice plan create \
  --name $PLAN_NAME \
  --resource-group $RESOURCE_GROUP \
  --sku B1 \
  --is-linux

# 4. 建立 Web App
az webapp create \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --plan $PLAN_NAME \
  --runtime "PYTHON:3.11"

# 5. 設定啟動命令
az webapp config set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --startup-file "startup.sh"
```

#### 方法 B: 使用 Azure Portal

1. 登入 [Azure Portal](https://portal.azure.com)
2. 建立新的 **Web App**
3. 設定：
   - **Runtime**: Python 3.11
   - **Operating System**: Linux
   - **Region**: East Asia
   - **Pricing Tier**: B1 或以上

### Step 3: 設定環境變數

在 Azure Portal 或使用 CLI 設定：

```bash
az webapp config appsettings set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --settings \
    AZURE_STT_ENDPOINT="your_stt_endpoint" \
    AZURE_STT_API_KEY="your_stt_key" \
    AZURE_STT_MODEL="gpt-4o-transcribe-diarize-a30335" \
    AZURE_IMAGE_ENDPOINT="your_image_endpoint" \
    AZURE_IMAGE_API_KEY="your_image_key" \
    STATIC_DIR="static/generated" \
    CLEANUP_DAYS="30" \
    PORT="8000" \
    PYTHONUNBUFFERED="1" \
    SCM_DO_BUILD_DURING_DEPLOYMENT="true"
```

或在 Azure Portal:
1. 進入 Web App → **Configuration** → **Application settings**
2. 新增上述環境變數

### Step 4: 部署程式碼

#### 方法 A: 從 GitHub 部署（推薦）

```bash
# 1. 提交並推送到 GitHub
git add .
git commit -m "Ready for Azure deployment"
git push origin main

# 2. 設定 GitHub 部署
az webapp deployment source config \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --repo-url https://github.com/R300-AI/FY115_Voice2Image_digitalFrame.git \
  --branch main \
  --manual-integration
```

或在 Azure Portal:
1. Web App → **Deployment Center**
2. 選擇 **GitHub**
3. 授權並選擇 repository 和 branch
4. 儲存

#### 方法 B: 本地部署

```bash
# 使用 Azure CLI 部署
cd /media/r300/1T/A30335/voice2image/2026_V1
az webapp up \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --runtime "PYTHON:3.11"
```

### Step 5: 驗證部署

```bash
# 檢查應用程式 URL
az webapp show \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --query defaultHostName \
  --output tsv

# 測試健康檢查
curl https://$APP_NAME.azurewebsites.net/health
```

---

## 🔧 部署後設定

### 1. 設定自訂網域（選用）

```bash
az webapp config hostname add \
  --webapp-name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --hostname "voice2image.yourdomain.com"
```

### 2. 啟用 HTTPS（自動）

Azure 自動提供 SSL 憑證，HTTPS 預設啟用。

### 3. 設定日誌串流

```bash
# 啟用應用程式日誌
az webapp log config \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --application-logging filesystem \
  --level information

# 查看即時日誌
az webapp log tail \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP
```

### 4. 設定自動擴展（選用）

在 Azure Portal:
1. Web App → **Scale up** (垂直擴展) 或 **Scale out** (水平擴展)
2. 設定規則

---

## 📁 專案結構（部署後）

```
/home/site/wwwroot/
├── app.py                      # FastAPI 主應用
├── startup.sh                  # 啟動腳本
├── gunicorn_config.py          # Gunicorn 配置
├── requirements.txt            # Python 依賴
├── stt_service.py             # STT 服務
├── image_service.py           # 圖片生成服務
├── cleanup_service.py         # 清理服務
├── metadata_service.py        # 元資料服務
├── static/
│   ├── frontend/              # 前端靜態檔案
│   │   ├── index.html
│   │   ├── assets/
│   │   └── ...
│   └── generated/             # 生成的圖片
└── logs/                      # 日誌目錄
```

---

## 🔍 故障排除

### 1. 應用程式無法啟動

```bash
# 查看日誌
az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP

# 檢查啟動命令
az webapp config show --name $APP_NAME --resource-group $RESOURCE_GROUP
```

常見問題：
- ✅ 確認 `startup.sh` 有執行權限
- ✅ 確認 Python 版本正確
- ✅ 確認所有環境變數已設定

### 2. 靜態檔案無法載入

- 確認前端已正確建置：`ls static/frontend/index.html`
- 確認 `app.py` 有掛載靜態檔案路徑

### 3. API 回應 502 錯誤

- 檢查 Gunicorn timeout 設定
- 檢查 worker 數量
- 查看應用程式日誌

### 4. 記憶體不足

```bash
# 升級 App Service Plan
az appservice plan update \
  --name $PLAN_NAME \
  --resource-group $RESOURCE_GROUP \
  --sku B2
```

---

## 📊 監控與維護

### 1. Application Insights（推薦）

```bash
# 建立 Application Insights
az monitor app-insights component create \
  --app $APP_NAME-insights \
  --location $LOCATION \
  --resource-group $RESOURCE_GROUP

# 連結到 Web App
INSTRUMENTATION_KEY=$(az monitor app-insights component show \
  --app $APP_NAME-insights \
  --resource-group $RESOURCE_GROUP \
  --query instrumentationKey -o tsv)

az webapp config appsettings set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --settings APPINSIGHTS_INSTRUMENTATIONKEY=$INSTRUMENTATION_KEY
```

### 2. 查看效能指標

在 Azure Portal:
- Web App → **Metrics**
- 監控 CPU、記憶體、回應時間

### 3. 設定警示

建立警示規則，當錯誤率過高或回應時間過長時發送通知。

---

## 💰 成本估算

| Service Plan | vCPU | RAM | 價格/月 (台幣) |
|-------------|------|-----|---------------|
| B1          | 1    | 1.75GB | ~1,500 |
| B2          | 2    | 3.5GB  | ~3,000 |
| S1          | 1    | 1.75GB | ~2,300 |
| P1V2        | 1    | 3.5GB  | ~5,000 |

**建議**: 
- 開發/測試: B1
- 生產環境: B2 或 S1

---

## 🔐 安全性檢查清單

- ✅ 環境變數中的 API Key 已設定為 Secret
- ✅ CORS 只允許必要的來源
- ✅ HTTPS 已啟用
- ✅ 敏感檔案已加入 .gitignore
- ✅ 設定 IP 限制（如需要）
- ✅ 定期更新依賴套件

---

## 📞 支援資源

- [Azure App Service 文件](https://docs.microsoft.com/azure/app-service/)
- [Azure CLI 參考](https://docs.microsoft.com/cli/azure/)
- [FastAPI 部署指南](https://fastapi.tiangolo.com/deployment/)

---

## 🎯 快速命令參考

```bash
# 查看應用程式 URL
az webapp show -n $APP_NAME -g $RESOURCE_GROUP --query defaultHostName -o tsv

# 重啟應用程式
az webapp restart -n $APP_NAME -g $RESOURCE_GROUP

# 查看即時日誌
az webapp log tail -n $APP_NAME -g $RESOURCE_GROUP

# 停止應用程式
az webapp stop -n $APP_NAME -g $RESOURCE_GROUP

# 啟動應用程式
az webapp start -n $APP_NAME -g $RESOURCE_GROUP

# 刪除應用程式
az webapp delete -n $APP_NAME -g $RESOURCE_GROUP

# 查看環境變數
az webapp config appsettings list -n $APP_NAME -g $RESOURCE_GROUP
```
