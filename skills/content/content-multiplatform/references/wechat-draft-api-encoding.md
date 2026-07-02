# 微信公众号草稿箱 API 编码说明

> 更新：2026-06-12 — 新增验证脚本和蛮子操作指引

## 现象

调用 `draft/get` 或 `draft/batchget` 接口时，返回的 JSON 中 `title`/`author`/`digest`/`content` 字段值显示为双层 unicode 转义序列：

```json
{
  "title": "\\u9999\\u6e2f\\u5f00\\u6237\\u672a\\u5173\\u95ed\\u4e09\\u53e5\\u8bdd",
  "author": "Claire",
  "digest": "\\u5185\\u5730\\u4eba\\u8d74\\u6e2f\\u5f00\\u6237\\u672a\\u5173\\u95ed",
  "content": "<p>2026\\u5e746\\u67086\\u65e5\\uff0c\\u9999\\u6e2f..."
}
```

## 本质原因

这是微信 API 返回 JSON 时的编码方式，不代表内容损坏：
- 单层转义 `\uXXXX` = Python 字符串显示
- 双层转义 `\\uXXXX` = JSON 序列化后的存储状态

内容实际上**已正确存储**，只是返回时多了一层转义。

## 验证方法（Python）

```python
import requests, json

APPID = 'wx37f93a23f90770b4'
APPSECRET = 'c5fc89db461f4de7d55b65091979ce66'
r = requests.get('https://api.weixin.qq.com/cgi-bin/token', params={'grant_type': 'client_credential', 'appid': APPID, 'secret': APPSECRET}, timeout=15)
token = r.json()['access_token']

rp = requests.post('https://api.weixin.qq.com/cgi-bin/draft/get', params={'access_token': token}, json={'media_id': media_id}, timeout=20)
d = rp.json()
news = d['news_item'][0]

# 验证 title
print('title:', news['title'])  # 显示 \\uXXXX

# 验证 content（正文）
raw = news['content']
decoded = raw.encode('utf-8').decode('unicode_escape')
print(decoded[:200])  # 解码后正常显示中文 = 草稿内容正确
```

判断标准：
- `encode().decode('unicode_escape')` 后内容正常显示中文 → **草稿内容正确，不必删除重推**
- 解码后内容仍乱码 → 真正损坏，需要重推

## 蛮子操作指引

当蛮子说"草稿乱码"时：
1. **不要立即删除草稿**
2. 让蛮子去草稿箱点"预览"看看实际显示
3. 预览正常 → 正常发布
4. 预览也乱码 → 才需要删掉重来

## 字段字节限制（2026-06-12 验证）

| 字段 | 限制 | 实测 |
|------|------|------|
| title | ≤32 字节 | 中文1字≈3字节，约10字上限 |
| author | ≤8 字节 | "Claire"=7字节安全，"环球经纪人Claire"超 |
| digest | ≤120 字节 | 中文约40字上限，含标点约33字 |

**症状**：超限时报 `errcode 45004`。

**解法**：
1. title 压缩到10字以内（如"香港开户未关闭三句话"）
2. author 只用"Claire"
3. digest 压缩到33字节以内（如"开户未关闭三大监管信号"）
4. 推成功后去微信公众平台网页端手动改回正式内容

## 批量清空草稿箱脚本

草稿箱有大量旧草稿时，`draft/batchget` 每次最多返回20篇，需循环删除：

```python
import requests

APPID = 'wx37f93a23f90770b4'
APPSECRET = 'c5fc89db461f4de7d55b65091979ce66'
r = requests.get('https://api.weixin.qq.com/cgi-bin/token', params={'grant_type': 'client_credential', 'appid': APPID, 'secret': APPSECRET}, timeout=15)
token = r.json()['access_token']

while True:
    r = requests.post('https://api.weixin.qq.com/cgi-bin/draft/batchget',
                      params={'access_token': token},
                      json={'offset': 0, 'count': 50}, timeout=20)
    items = r.json().get('item', [])
    if not items:
        print("All drafts deleted.")
        break
    for item in items:
        media_id = item['media_id']
        rd = requests.post('https://api.weixin.qq.com/cgi-bin/draft/delete',
                          params={'access_token': token},
                          json={'media_id': media_id}, timeout=10)
        print(f"Del {media_id[:20]}: {rd.json().get('errmsg', 'ok')}")
```

## 凭证

- App ID: `wx37f93a23f90770b4`
- App Secret: 在 `~/.hermes/secret&API.md` 查找