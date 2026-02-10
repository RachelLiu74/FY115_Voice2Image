# 🚀 Azure Local Git 部署指南（不需要 GitHub OAuth）

## ✅ 這個方法的優點
- ❌ **不需要** GitHub OAuth 授權
- ✅ 直接從本地 Git 推送到 Azure
- ✅ 使用簡單的用戶名/密碼認證
- ✅ 快速部署（2-3 分鐘）

---

## 📋 部署步驟

### 步驟 1: 獲取部署憑證

執行以下命令獲取您的部署憑證：

```bash
cd /media/r300/1T/A30335/voice2image/2026_V1

# 獲取憑證
az webapp deployment list-publishing-profiles \
  --name voice2imgtest \
  --resource-group a30335-smartfactory-aoi \
  --query "[?publishMethod=='MSDeploy'].{userName:userName, userPWD:userPWD}" \
  -o table
```

您會看到類似這樣的輸出：
```
UserName                              UserPWD
------------------------------------  --------------------------------
$voice2imgtest                        xxxxxxxxxxxxxxxxxxxx
```

**記下這些憑證！**

---

### 步驟 2: 設定 Git 遠端

```bash
cd /media/r300/1T/A30335/voice2image/2026_V1

# 移除舊的 azure 遠端（如果有）
git remote remove azure 2>/dev/null || true

# 添加 Azure Git 遠端
git remote add azure https://voice2imgtest-cse8a2bhd5a9ckfw.scm.centralus-01.azurewebsites.net/voice2imgtest.git
```

---

### 步驟 3: 推送到 Azure

```bash
# 推送當前分支到 Azure 的 master 分支
git push azure main:master
```

**重要：** 推送時會要求輸入憑證：
- **Username**: 從步驟 1 獲取的 userName（通常是 `$voice2imgtest`）
- **Password**: 從步驟 1 獲取的 userPWD

---

### 步驟 4: 等待部署完成

推送成功後，您會看到類似的輸出：
```
remote: Deployment successful.
remote: Updating branch 'master'.
To https://voice2imgtest-cse8a2bhd5a9ckfw.scm.centralus-01.azurewebsites.net/voice2imgtest.git
```

---

### 步驟 5: 測試應用程式

等待 1-2 分鐘讓應用程式完全啟動，然後訪問：

- 🏠 **前端**: https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/
- 📚 **API 文件**: https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/docs
- ❤️ **健康檢查**: https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net/health

---

## 🔧 一鍵部署腳本

或者，執行我建立的自動化腳本：

```bash
cd /media/r300/1T/A30335/voice2image/2026_V1

# 方法 1: 使用互動式腳本（會提示輸入憑證）
bash deploy_git_interactive.sh

# 方法 2: 查看部署日誌
az webapp log tail \
  --name voice2imgtest \
  --resource-group a30335-smartfactory-aoi
```

---

## 📝 未來更新部署

設定完成後，每次更新只需：

```bash
cd /media/r300/1T/A30335/voice2image/2026_V1

# 1. 提交變更
git add .
git commit -m "Update application"

# 2. 推送到 Azure
git push azure main:master
```

Git 會記住您的憑證（如果設定了 credential helper）。

---

## 🔐 儲存憑證（可選）

如果想讓 Git 記住憑證，執行：

```bash
# 在記憶體中儲存憑證（15 分鐘）
git config --global credential.helper cache

# 或永久儲存（較不安全）
git config --global credential.helper store
```

---

## 🆘 常見問題

### 問題 1: 認證失敗
**解決方案：**
- 確認用戶名包含 `$` 符號（例如 `$voice2imgtest`）
- 確認密碼正確（區分大小寫）
- 在命令行中手動輸入，不要複製貼上

### 問題 2: 推送被拒絕
**解決方案：**
```bash
# 強制推送
git push azure main:master --force
```

### 問題 3: 部署卡住
**解決方案：**
- 查看 Azure Portal 的部署日誌
- 或執行：`az webapp log tail -n voice2imgtest -g a30335-smartfactory-aoi`

---

## ✅ 總結

這個方法：
1. ✅ **不需要** GitHub OAuth 授權
2. ✅ 使用簡單的用戶名/密碼
3. ✅ 直接推送到 Azure
4. ✅ 支持持續部署

**立即開始：執行步驟 1 獲取憑證！**
