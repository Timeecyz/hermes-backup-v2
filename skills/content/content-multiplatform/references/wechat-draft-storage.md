#微信公众号草稿箱 · 存储与检索手册

> 2026-06-08 踩坑记录：WeChat `draft/add` API 存储中文 HTML 时编码损坏，手动粘贴到草稿箱是更可靠的替代方案。

---

## 两种写入方式对比

| 方式 | API端点 | 中文表现 | 可靠性 |
|------|---------|---------|--------|
| `draft/add` API | `POST /cgi-bin/draft/add` | ❌ 取回时乱码 `â\x80\x98...` | 不推荐 |
| 手动粘贴 | 飞书发内容 → 蛮子手动粘贴草稿箱 | ✅ 正常 | **推荐** |

---

## 蛮子的发布流程（已固化）

1. AI写完文章 → 发飞书给蛮子审阅
2. 蛮子手动粘贴到草稿箱（不走 API 推送）
3. 作者落款：**环球经纪人Claire**

> 这是她的明确偏好，不要改变。如果她要求走 API 推送，再启用 `draft/add`。

---

## 检查草稿箱

### 1. 列出所有草稿

```python
import requests, json

APPID = "wx37f93a23f90770b4"
APPSECRET = "c5fc89db461f4de7d55b65091979ce66"

r = requests.get(
    'https://api.weixin.qq.com/cgi-bin/token',
    params={'grant_type': 'client_credential', 'appid': APPID, 'secret': APPSECRET, 'type': 'stable'},
    timeout=15
)
ntoken = r.json()['access_token']

list_url = f'https://api.weixin.qq.com/cgi-bin/draft/batchget?access_token={token}'
data = json.dumps({"offset": 0, "count": 50}).encode()
req = requests.post(list_url, data=data, headers={'Content-Type': 'application/json'}, timeout=10)
drafts = req.json()

def decode(s):
    return s.encode('latin-1').decode('utf-8', errors='replace')
for i, item in enumerate(drafts["item"]):
    content = item["content"]["news_item"][0]
    title = decode(content['title'])
    media_id = item["media_id"]
    print(f"[{i}] {title}  |  media_id: {media_id}")
```

### 2. 读取单篇草稿内容

```
GET https://api.weixin.qq.com/cgi-bin/draft/get?access_token={token}&media_id={media_id}
```

> ⚠️ 注意：即使是手动粘贴进草稿箱的文章，通过 `draft/get` 取回时中文也可能显示为乱码。这是 **API 存储格式问题，不影响实际发布后的显示**。以 WeChat 后台看到的为准。

### 3. 删除草稿

```
POST https://api.weixin.qq.com/cgi-bin/draft/delete?access_token={token}
Body: {"media_id": "..."}
```

---

## WeChat 后台显示 vs API 取回不一致

| 来源 | 中文显示 |
|------|---------|
| WeChat 后台（手动查看草稿箱） | ✅ 正常 |
| `draft/get` API 取回 | ❌ 乱码（`â\x80\x98...`） |
| 实际发布后文章 | ✅ 正常 |

**结论**：草稿箱检查以 WeChat 后台为准，不要依赖 API 取回的内容判断文章是否正常。

---

## WeChat API 凭证

```
AppID:    wx37f93a23f90770b4
AppSecret: c5fc89db461f4de7d55b65091979ce66
```

存储位置：`~/.hermes/secret&API.md`（勿硬编码到 skill）

---

## 相关坑点速查

- `draft/add` API写中文 HTML → 取回乱码：**已知问题，手动粘贴是唯一可靠方案**
- 检查草稿内容 → 用 `draft/batchget` 列表 + WeChat 后台手动确认，不用 `draft/get` 的内容
- 凭证找不到 → 查 `~/.hermes/secret&API.md`