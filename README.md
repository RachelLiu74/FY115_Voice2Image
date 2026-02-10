# Voice-to-Image Service

用語音描述，AI 幫你創造圖片 - 支援中文、日文、英文自動辨識

## 專案架構

```
2026_V1/
├── app.py                    # FastAPI 主程式
├── stt_service.py            # Azure STT 語音轉文字服務
├── image_service.py          # Azure Image Generation 圖片生成服務
├── cleanup_service.py        # 圖片檔案清理排程服務 (30天)
├── requirements.txt          # Python 依賴套件
├── .env                      # 環境變數設定檔
├── static/
│   └── generated/           # 生成的圖片儲存目錄
└── frontend/                # React 前端 (Vite + TypeScript)
    ├── src/
    │   ├── App.tsx          # 主應用程式
    │   └── components/
    │       └── AudioRecorder.tsx  # 麥克風錄音元件
    ├── package.json
    └── .env
```

## 功能特色

- **多語言語音辨識**：自動識別中文、日文、英文 (Azure Whisper)
- **麥克風整合**：瀏覽器錄音 (MediaRecorder API) + 音檔上傳
- **AI 圖片生成**：根據語音內容生成高品質圖片 (gpt-image-1)
- **URL 下載**：圖片儲存為靜態檔案，提供下載連結
- **自動清理**：每日凌晨 2 點自動刪除 30 天前的圖片

## 快速開始

### 1. 後端啟動

```bash
# 啟動 conda 環境
conda activate v2img

# 進入專案目錄
cd /media/r300/1T/A30335/voice2image/2026_V1

# 啟動 FastAPI 伺服器
python app.py
```

後端將在 `http://0.0.0.0:5050` 啟動

### 2. 前端啟動

```bash
# 進入前端目錄
cd /media/r300/1T/A30335/voice2image/2026_V1/frontend

# 安裝依賴 (首次執行)
npm install

# 啟動開發伺服器
npm run dev -- --host 0.0.0.0 --port 5177
```

前端將在 `http://localhost:5177` 啟動

### 3. 訪問應用

開啟瀏覽器訪問 `http://localhost:5177`

## API 端點

### 主要端點

- **POST `/api/voice-to-image`**
  - 上傳音檔並生成圖片
  - 參數：
    - `audio`: 音檔檔案 (multipart/form-data)
    - `language` (可選): 語言代碼 (zh/ja/en)，預設自動偵測
    - `enhance_prompt` (可選): 是否優化提示詞，預設 true
  - 回傳：
    ```json
    {
      "transcript": "語音轉文字內容",
      "language": "zh",
      "image_url": "/static/generated/20260120_163042_a1b2c3d4.png",
      "filename": "20260120_163042_a1b2c3d4.png",
      "prompt": "優化後的提示詞"
    }
    ```

- **POST `/api/transcribe`**
  - 僅進行語音轉文字 (測試用)
  - 參數同上
  - 回傳：
    ```json
    {
      "text": "轉錄文字",
      "language": "zh",
      "duration": 5.2
    }
    ```

- **GET `/health`**
  - 健康檢查
  - 回傳：`{"status": "healthy"}`

- **POST `/api/admin/cleanup`**
  - 手動觸發檔案清理 (管理員用)

## 環境變數

### 後端 (.env)

```env
# Azure OpenAI STT
AZURE_STT_ENDPOINT=https://mb230-m8wkw7oi-swedencentral.cognitiveservices.azure.com/...
AZURE_STT_API_KEY=your_api_key
AZURE_STT_MODEL=gpt-4o-transcribe-diarize-a30335

# Azure OpenAI Image Generation
AZURE_IMAGE_ENDPOINT=https://a3033-mkgm1fwp-polandcentral.cognitiveservices.azure.com/...
AZURE_IMAGE_API_KEY=your_api_key

# 應用設定
STATIC_DIR=static/generated
CLEANUP_DAYS=30
API_HOST=0.0.0.0
API_PORT=5050
```

### 前端 (.env)

```env
VITE_PROXY_TARGET=http://localhost:5050
```

## 使用流程

1. **錄音**：點擊「開始錄音」，說出圖片描述，點擊「停止錄音」
2. **上傳**：或點擊「上傳音檔」選擇現有音檔
3. **處理**：系統自動進行語音轉文字 → 圖片生成
4. **下載**：顯示生成的圖片，點擊「下載圖片」儲存

## 技術棧

### 後端
- FastAPI 0.115.0
- Uvicorn (ASGI server)
- HTTPX (async HTTP client)
- APScheduler (定時任務)
- Pillow (圖片處理)

### 前端
- React 18
- TypeScript
- Vite 5
- Tailwind CSS 3
- Axios (HTTP client)
- Lucide React (圖示)

## 注意事項

1. **瀏覽器權限**：首次使用需授權麥克風存取權限
2. **音檔格式**：支援 mp3, wav, m4a, webm, ogg, flac
3. **檔案大小**：Azure Whisper 限制 25MB
4. **圖片儲存**：圖片保留 30 天後自動刪除
5. **網路要求**：需連接 Azure OpenAI 服務

## 開發指令

### 後端
```bash
# 安裝依賴
pip install -r requirements.txt

# 啟動開發伺服器 (hot reload)
python app.py
```

### 前端
```bash
# 安裝依賴
npm install

# 開發模式
npm run dev

# 建置生產版本
npm run build

# 預覽建置結果
npm run preview
```

## 故障排除

### 麥克風無法存取
- 確認瀏覽器已授予麥克風權限
- Chrome/Edge: 檢查 `chrome://settings/content/microphone`
- 使用「上傳音檔」功能作為替代方案

### 圖片無法載入
- 確認後端 `/static` 路徑正確掛載
- 檢查 `static/generated/` 目錄權限
- 查看 FastAPI 日誌是否有錯誤

### API 連接失敗
- 確認後端伺服器已啟動 (`http://localhost:5050/health`)
- 檢查前端 `.env` 中的 `VITE_PROXY_TARGET`
- 查看瀏覽器開發者工具 Network 面板

## 展示範例

### 輸出結果

語音輸入後生成的圖片範例：

![Demo Output](demo/demo_output.png)

### 操作示範影片

完整的語音轉圖片操作流程：

[📹 觀看示範影片](demo/demo_video.mp4)

## License

MIT

## ITRI 

Voice-to-Image 服務已啟動成功！

🌐 訪問網址
- 前端 (使用者介面)
  - http://localhost:5177
  - http://140.96.77.13:5177
- 後端 API
  - http://0.0.0.0:5050
  - http://140.96.77.13:5050/docs

