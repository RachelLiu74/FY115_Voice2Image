# Azure 部署驗證報告

**應用程式 URL:** https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net

## 📋 快速訪問連結

- 🏠 **前端應用:** https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/
- 📚 **API 文件:** https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/docs
- ❤️ **健康檢查:** https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/health
- 📖 **ReDoc 文件:** https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/redoc

## ✅ 驗證檢查清單

請在瀏覽器中手動測試以下項目：

### 1. 前端測試
- [ ] 打開首頁，確認 UI 正常顯示
- [ ] 測試錄音功能（需要麥克風權限）
- [ ] 測試上傳音檔功能
- [ ] 檢查風格選擇器是否正常
- [ ] 檢查圖片設定是否正常

### 2. API 測試
- [ ] 訪問 `/docs` 確認 Swagger UI 正常顯示
- [ ] 訪問 `/health` 確認返回健康狀態
- [ ] 在 Swagger UI 中測試 `/api/transcribe` 端點
- [ ] 在 Swagger UI 中測試 `/api/generate-image` 端點
- [ ] 測試圖片下載功能

### 3. 功能測試
- [ ] 錄音 → 語音轉文字
- [ ] 文字 → 生成圖片
- [ ] 下載生成的圖片
- [ ] 檢查生成的圖片品質

## 🔍 除錯資訊

如果遇到問題，請檢查：

### Azure Portal 檢查步驟

1. **查看部署狀態**
   - 進入 Web App → Deployment Center
   - 檢查最新部署的狀態
   - 確認 GitHub 同步成功

2. **查看應用程式日誌**
   ```bash
   # 在 Azure Portal
   Web App → Log stream
   ```
   或使用 Azure CLI：
   ```bash
   az webapp log tail --name voice2imgtest --resource-group a30335-smartfactory-aoi
   ```

3. **檢查環境變數**
   - Web App → Configuration → Application settings
   - 確認所有必要的環境變數都已設定：
     - AZURE_STT_ENDPOINT
     - AZURE_STT_API_KEY
     - AZURE_STT_MODEL
     - AZURE_IMAGE_ENDPOINT
     - AZURE_IMAGE_API_KEY
     - STATIC_DIR
     - PORT
     - PYTHONUNBUFFERED

4. **檢查啟動命令**
   - Web App → Configuration → General settings
   - 確認 Startup Command: `startup.sh`

### 常見問題

#### 問題 1: 應用程式啟動緩慢或超時
**解決方案：**
- 首次冷啟動可能需要 1-2 分鐘
- 升級到更高的 App Service Plan (B2 或以上)

#### 問題 2: 502 Bad Gateway
**原因：** 應用程式未正常啟動
**檢查：**
- 查看 Log Stream 中的錯誤訊息
- 確認 `startup.sh` 有執行權限
- 確認 Python 版本正確 (3.11)

#### 問題 3: 靜態檔案 404
**原因：** 前端建置檔案未正確複製
**解決：**
- 確認 `static/frontend/` 目錄存在
- 重新執行 `./build_deploy.sh`
- 重新提交到 Git

#### 問題 4: API 錯誤 (500)
**原因：** 環境變數未設定或設定錯誤
**檢查：**
- Azure Portal 中的環境變數
- API Key 是否正確
- Endpoint URL 是否正確

## 📊 效能監控

建議設定 Application Insights：

```bash
# 建立 Application Insights
az monitor app-insights component create \
  --app voice2imgtest-insights \
  --location centralus \
  --resource-group a30335-smartfactory-aoi

# 取得 Instrumentation Key 並設定到 Web App
```

## 🎯 測試腳本使用方式

在本地 bash 終端執行：

```bash
cd /media/r300/1T/A30335/voice2image/2026_V1
bash test_azure_deployment.sh
```

這會自動測試所有端點並生成報告。

## 📞 需要協助？

如果遇到任何問題：
1. 查看 Azure Portal 的 Log Stream
2. 檢查部署日誌
3. 確認環境變數設定
4. 測試本地環境是否正常

---

**部署日期：** 2026-02-09  
**Git Commit:** 049daf2  
**部署方式：** GitHub 連續部署
