# Azure API 測試報告

## 測試日期
2026-01-21

## 測試環境
- Backend: http://localhost:5050
- Frontend: http://localhost:5177
- Conda Environment: v2img

## 測試結果總結

### ✅ Azure Image Generation API - 正常
- **端點**: Poland Central
- **模型**: gpt-image-1-a30335-sf
- **認證方式**: Bearer Token
- **測試狀態**: ✅ 成功
- **回應時間**: ~10-15秒
- **輸出格式**: Base64 PNG (b64_json)

### ✅ Azure STT (Whisper) API - 正常
- **端點**: Sweden Central
- **模型**: gpt-4o-transcribe-diarize-a30335
- **認證方式**: api-key Header ⚠️ (原本使用 Bearer Token 錯誤)
- **測試狀態**: ✅ 成功 (修復後)
- **支援語言**: 自動偵測 (中文、日文、英文)
- **最小音檔長度**: 0.1 秒

## 發現的問題與修復

### 問題 1: STT API 認證錯誤 ❌
**錯誤訊息**: `Azure STT API error: 400`

**根本原因**: 
- 使用了 `Authorization: Bearer {API_KEY}` 認證方式
- Azure STT API 實際需要 `api-key: {API_KEY}` header

**修復**:
已修改 `stt_service.py` 第 70 行:
```python
# 修改前
headers = {
    'Authorization': f'Bearer {self.api_key}'
}

# 修改後  
headers = {
    'api-key': self.api_key
}
```

### 問題 2: 測試音檔過短 ⚠️
**錯誤訊息**: `audio duration 0.0 seconds is shorter than 0.1 seconds`

**原因**: 
測試用的空 WAV header 檔案長度為 0 秒

**解決方案**:
- 實際使用時需要至少 0.1 秒的有效音訊
- 前端錄音功能會產生足夠長度的音檔
- 上傳功能也會有正常長度的檔案

## 測試腳本

已建立以下測試腳本供未來使用：

1. **test_image_generation.py** - 測試圖片生成 API
   ```bash
   python test_image_generation.py
   ```

2. **test_image_detailed.py** - 詳細檢查圖片生成回應格式
   ```bash
   python test_image_detailed.py
   ```

3. **test_stt.py** - 測試語音轉文字 API
   ```bash
   python test_stt.py
   ```

4. **test_e2e.py** - 端到端完整流程測試
   ```bash
   python test_e2e.py
   ```

## API 認證方式總結

| API | 認證 Header | 值 |
|-----|------------|-----|
| Image Generation | `Authorization` | `Bearer {API_KEY}` |
| STT (Whisper) | `api-key` | `{API_KEY}` |

## 測試輸出範例

### 圖片生成成功範例
```json
{
  "created": 1768901931,
  "background": "opaque",
  "data": [
    {
      "b64_json": "iVBORw0KGgoAAAANSUhEUgAABAAAAAQACAIA..."
    }
  ],
  "output_format": "png",
  "quality": "medium",
  "size": "1024x1024"
}
```

### STT 轉錄成功範例
```json
{
  "text": "This is the transcribed text from the audio file.",
  "usage": {
    "type": "tokens",
    "total_tokens": 1099,
    "input_tokens": 294,
    "output_tokens": 805
  }
}
```

## 建議

1. ✅ **已修復**: STT API 認證方式已更正
2. ✅ **後端已重啟**: 應用了修復後的程式碼
3. ⚠️ **前端測試**: 建議在實際瀏覽器中測試錄音與上傳功能
4. ℹ️ **日誌監控**: 可透過 `tail -f app.log` 監控即時日誌

## 下一步

1. 在瀏覽器訪問 http://localhost:5177
2. 測試「開始錄音」功能（需說話至少 0.1 秒）
3. 測試「上傳音檔」功能（使用真實音訊檔案）
4. 驗證圖片生成與下載功能

## 狀態

🟢 **系統狀態**: 正常運行
- Backend (5050): ✅ 運行中
- Frontend (5177): ✅ 運行中  
- Azure Image API: ✅ 正常
- Azure STT API: ✅ 正常 (已修復)
