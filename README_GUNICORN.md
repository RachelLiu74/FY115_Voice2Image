# Voice2Image V2 - Gunicorn 部署版本

這個版本針對 Azure App Service 使用 Gunicorn 進行了優化。

## 主要變更

### 1. 應用程式架構
- **app.py**: FastAPI 應用保持不變，移除了 `if __name__ == "__main__"` 的直接執行方式
- Gunicorn 直接使用 `app:app` WSGI 應用對象

### 2. Gunicorn 配置優化
- **gunicorn_config.py**: 
  - Workers: 固定 2 個（適合 Azure B1 tier）
  - Worker class: `uvicorn.workers.UvicornWorker` (ASGI for FastAPI)
  - Timeout: 300 秒（支援長時間圖片生成）
  - 添加 `max_requests` 防止記憶體洩漏
  - 自動綁定 Azure 的 PORT 環境變數

### 3. 啟動腳本
- **start_gunicorn.sh**: 本地測試用啟動腳本
- **startup.sh**: Azure App Service 使用

## 本地測試

```bash
cd /media/r300/1T/A30335/voice2image/2026_V2

# 方式 1: 使用配置檔
gunicorn app:app -c gunicorn_config.py

# 方式 2: 使用啟動腳本
./start_gunicorn.sh

# 方式 3: 開發模式（使用 uvicorn）
python app.py
```

## Azure 部署

### 啟動命令
在 Azure Portal 設定：
```bash
gunicorn app:app --bind=0.0.0.0:8000 --worker-class=uvicorn.workers.UvicornWorker --workers=2 --timeout=300
```

或使用配置檔：
```bash
gunicorn app:app -c gunicorn_config.py
```

### 必要環境變數
```bash
# Azure 自動設定
PORT=8000
WEBSITES_PORT=8000

# 可選配置
GUNICORN_WORKERS=2
PYTHONUNBUFFERED=1

# 應用程式配置（同 V1）
AZURE_STT_ENDPOINT=...
AZURE_STT_API_KEY=...
AZURE_IMAGE_ENDPOINT=...
AZURE_IMAGE_API_KEY=...
```

## 與 V1 的差異

| 功能 | V1 | V2 |
|------|----|----|
| 執行方式 | `python app.py` (uvicorn) | `gunicorn app:app` |
| 生產環境 | Uvicorn | Gunicorn + Uvicorn workers |
| Worker 管理 | 單一 process | 多個 workers (process pool) |
| 自動重啟 | 需手動 | Gunicorn 自動管理 |
| 負載均衡 | 無 | Gunicorn 內建 |
| Azure 相容 | 需調整 | 原生支援 |

## 優點

✅ **Process 管理**: Gunicorn 自動管理多個 worker processes  
✅ **自動重啟**: Worker crash 時自動重啟  
✅ **記憶體控制**: `max_requests` 定期重啟 worker  
✅ **Graceful shutdown**: 平滑關閉，完成現有請求  
✅ **Azure 原生**: 完全符合 Azure App Service 標準

## 監控

### 查看日誌
```bash
# Azure CLI
az webapp log tail --name voice2imgtest --resource-group a30335-smartfactory-aoi

# 本地
tail -f logs/*.log
```

### 健康檢查
```bash
curl http://localhost:8000/health
```

## 疑難排解

### Workers 無法啟動
- 檢查 PORT 環境變數
- 確認 `uvicorn[standard]` 已安裝
- 查看錯誤日誌

### 請求超時
- 增加 `timeout` 值（圖片生成需要較長時間）
- 檢查 Azure OpenAI 配額

### 記憶體不足
- 減少 workers 數量
- 降低 `max_requests` 值
- 升級 Azure App Service Plan

## 部署檢查清單

- [ ] runtime.txt 包含 `python-3.11`
- [ ] requirements.txt 包含 `gunicorn` 和 `uvicorn[standard]`
- [ ] 環境變數已設定
- [ ] WEBSITES_PORT=8000
- [ ] 啟動命令使用 gunicorn
- [ ] Frontend 已 build 並複製到 static/frontend/
