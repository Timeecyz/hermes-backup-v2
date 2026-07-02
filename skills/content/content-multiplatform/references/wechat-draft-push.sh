#!/bin/bash
# 微信公众号草稿箱推送脚本
# 必须用curl，禁止用Python requests（中文UTF-8编码bug）
# 用法: bash wechat-draft-push.sh

set -e

APPID="wx37f93a23f90770b4"
APPSECRET=$(grep 'wx.*secret' ~/.hermes/secret\&API.md 2>/dev/null | head -1 | awk -F: '{print $2}' | tr -d ' ' || echo "NOT_FOUND")

# Fallback: read from known location
if [ "$APPSECRET" = "NOT_FOUND" ] || [ -z "$APPSECRET" ]; then
    APPSECRET="c5fc89db461f4de7d55b65091979ce66"
fi

echo "Getting access token..."
TOKEN=$(curl -s "https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid=$APPID&secret=$APPSECRET" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

echo "Pushing draft..."
RESULT=$(curl -s -X POST \
    "https://api.weixin.qq.com/cgi-bin/draft/add?access_token=$TOKEN" \
    -H "Content-Type: application/json; charset=utf-8" \
    --data-binary @/tmp/draft_payload.json)

echo "Result: $RESULT"

if command -v python3 &>/dev/null; then
    echo "$RESULT" | python3 -c "import sys,json; d=json.load(sys.stdin); print('media_id:', d.get('media_id','NONE'))"
fi