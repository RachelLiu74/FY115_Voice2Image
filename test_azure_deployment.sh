#!/bin/bash
# Azure Web App 部署驗證腳本

APP_URL="https://voice2imgtest-cse8a2bhd5a9ckfw.centralus-01.azurewebsites.net"

echo "=========================================="
echo "Azure Web App 部署驗證測試"
echo "URL: $APP_URL"
echo "=========================================="
echo ""

# 1. 測試健康檢查端點
echo "1. 測試健康檢查端點 (/health)..."
HEALTH_STATUS=$(curl -s -o /tmp/health_response.json -w "%{http_code}" "$APP_URL/health" 2>&1)
echo "   HTTP Status: $HEALTH_STATUS"
if [ "$HEALTH_STATUS" = "200" ]; then
    echo "   ✅ 健康檢查通過"
    cat /tmp/health_response.json | python3 -m json.tool 2>/dev/null || cat /tmp/health_response.json
else
    echo "   ❌ 健康檢查失敗"
    cat /tmp/health_response.json
fi
echo ""

# 2. 測試根路徑（前端）
echo "2. 測試前端頁面 (/)..."
ROOT_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$APP_URL/" 2>&1)
echo "   HTTP Status: $ROOT_STATUS"
if [ "$ROOT_STATUS" = "200" ]; then
    echo "   ✅ 前端頁面可訪問"
    # 檢查是否返回 HTML
    curl -s "$APP_URL/" | head -5
else
    echo "   ❌ 前端頁面無法訪問"
fi
echo ""

# 3. 測試 API 文件
echo "3. 測試 API 文件 (/docs)..."
DOCS_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$APP_URL/docs" 2>&1)
echo "   HTTP Status: $DOCS_STATUS"
if [ "$DOCS_STATUS" = "200" ]; then
    echo "   ✅ API 文件可訪問"
else
    echo "   ❌ API 文件無法訪問"
fi
echo ""

# 4. 測試靜態資源
echo "4. 測試前端靜態資源 (/static/frontend/)..."
STATIC_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$APP_URL/static/frontend/index.html" 2>&1)
echo "   HTTP Status: $STATIC_STATUS"
if [ "$STATIC_STATUS" = "200" ]; then
    echo "   ✅ 靜態資源可訪問"
else
    echo "   ❌ 靜態資源無法訪問"
fi
echo ""

# 5. 測試 OpenAPI JSON
echo "5. 測試 OpenAPI 規格 (/openapi.json)..."
OPENAPI_STATUS=$(curl -s -o /tmp/openapi.json -w "%{http_code}" "$APP_URL/openapi.json" 2>&1)
echo "   HTTP Status: $OPENAPI_STATUS"
if [ "$OPENAPI_STATUS" = "200" ]; then
    echo "   ✅ OpenAPI 規格可訪問"
    echo "   可用的端點："
    cat /tmp/openapi.json | python3 -c "import json, sys; data=json.load(sys.stdin); [print(f'     - {method.upper()} {path}') for path, methods in data.get('paths', {}).items() for method in methods.keys()]" 2>/dev/null || echo "   （無法解析端點列表）"
else
    echo "   ❌ OpenAPI 規格無法訪問"
fi
echo ""

# 6. 總結
echo "=========================================="
echo "測試總結"
echo "=========================================="
TOTAL=5
PASSED=0
[ "$HEALTH_STATUS" = "200" ] && ((PASSED++))
[ "$ROOT_STATUS" = "200" ] && ((PASSED++))
[ "$DOCS_STATUS" = "200" ] && ((PASSED++))
[ "$STATIC_STATUS" = "200" ] && ((PASSED++))
[ "$OPENAPI_STATUS" = "200" ] && ((PASSED++))

echo "通過: $PASSED/$TOTAL"
echo ""
echo "應用程式訪問網址："
echo "  - 前端: $APP_URL/"
echo "  - API 文件: $APP_URL/docs"
echo "  - 健康檢查: $APP_URL/health"
echo ""

if [ $PASSED -eq $TOTAL ]; then
    echo "✅ 所有測試通過！應用程式已成功部署"
    exit 0
else
    echo "⚠️  有 $((TOTAL-PASSED)) 個測試失敗，請檢查 Azure Portal 日誌"
    echo ""
    echo "除錯步驟："
    echo "  1. 檢查 Azure Portal → Log Stream"
    echo "  2. 確認環境變數已正確設定"
    echo "  3. 檢查 Deployment Center 的部署狀態"
    exit 1
fi
