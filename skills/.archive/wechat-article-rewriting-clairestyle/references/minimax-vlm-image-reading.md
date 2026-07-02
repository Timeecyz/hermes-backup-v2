# 公众号文章图片读取（MiniMax VLM）

## 背景

内置 `vision_analyze` 工具分析本地图片时持续返回 `404 page not found`，所有图片读取改用 MiniMax VLM API。

## MiniMax VLM 读图（标准方法）

**端点：**
```
POST https://api.minimaxi.com/v1/coding_plan/vlm
```

**请求体：**
```json
{
  "prompt": "问题",
  "image_url": "data:image/jpeg;base64,图片base64"
}
```

**认证：** Bearer Token Plan API Key

**Token Plan API Key（蛮子账号）：**
```
sk-cp-PD2c-39pNHfEpsgebr_24dER4BDalzJnbvVdF3Rhr581HdITO3X9CWd5mMmpvne3I_kNR4uFefbYhiwamhDauSAslren7d_2LQ2jzJSu0apzT3YWoO-OxRw
```

**返回：** 结果在 `content` 字段

**Python 调用（必须用 urllib，不用 curl）：**
```python
import json, urllib.request, base64

with open("/path/to/image.jpg", "rb") as f:
    img_bytes = f.read()
b64_img = base64.b64encode(img_bytes).decode()

payload = {
    "prompt": "提取图片中所有文字和数据",
    "image_url": f"data:image/jpeg;base64,{b64_img}"
}
data = json.dumps(payload).encode()
req = urllib.request.Request(
    "https://api.minimaxi.com/v1/coding_plan/vlm",
    data=data,
    headers={
        "Authorization": "Bearer sk-cp-PD2c-39pNHfEpsgebr_24dER4BDalzJnbvVdF3Rhr581HdITO3X9CWd5mMmpvne3I_kNR4uFefbYhiwamhDauSAslren7d_2LQ2jzJSu0apzT3YWoO-OxRw",
        "Content-Type": "application/json"
    },
    method="POST"
)
with urllib.request.urlopen(req, timeout=60) as resp:
    result = json.loads(resp.read())
content = result.get("content", "")
print(content)
```

## 注意事项

- 图片路径：`/home/agentuser/.hermes/image_cache/img_*.jpg`（飞书图片缓存）
- 多图读取：循环调用，每次一张，避免单次 payload 过大
- 大图处理：1749×1230 的 JPEG ~395KB，base64 后 ~527K 字符，在 Token Plan 限制内
- 不要用 `requests` 库，用 `urllib.request`（已验证无编码问题）