# weread 划线解析示例（bookId=636037）

## 从 `updated` 数组提取划线文本

```python
import urllib.request, json

key = "wrk-Xe508qCLT1mmtNkaRefYmgAA"
headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}

def call(api_name, **kwargs):
    payload = {"api_name": api_name, "skill_version": "1.0.5", **kwargs}
    req = urllib.request.Request(
        "https://i.weread.qq.com/api/agent/gateway",
        data=json.dumps(payload).encode(),
        headers=headers, method="POST"
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read())

book_id = "636037"
bm = call("/book/bookmarklist", bookId=book_id)

# 真正的划线在 updated 数组，不在 chapters[].bookmarks
updated = bm.get("updated", [])
print(f"Total marks: {len(updated)}")

# 按 chapterIdx 分组
from collections import defaultdict
by_chapter = defaultdict(list)
for mark in updated:
    by_chapter[mark["chapterIdx"]].append({
        "chapterUid": mark["chapterUid"],
        "chapterIdx": mark["chapterIdx"],
        "text": mark["markText"],
        "range": mark["range"],
        "colorStyle": mark["colorStyle"],
        "createTime": mark["createTime"],
    })

for idx in sorted(by_chapter.keys()):
    print(f"\n=== Chapter {idx} (uid={by_chapter[idx][0]['chapterUid']}) ===")
    for m in by_chapter[idx]:
        print(f"  [{m['range']}] {m['text'][:80]}")
```

## 已知章节结构（bookId=636037）

| chapterIdx | chapterUid | 章节 |
|-----------|-----------|------|
| 11 | 11 | 03 销售循环系统 |
| 10 | 10 | 02 客户开拓系统 |
| 9 | 9 | 01 成功信念系统 |
| 8 | 8 | 引言 销售高手训练的8大系统 |
| 7 | 7 | 自序 人生成功等于销售成功 |
| 4 | 4 | 推荐序二 岁月着色 |
| 3 | 3 | 推荐序一 《大保单销售》的高度 |
