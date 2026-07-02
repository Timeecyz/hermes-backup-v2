# 蛮子日记数据库

## 数据库信息

| 字段 | 值 |
|------|-----|
| Database ID | `318cd9aa-41cc-8098-803e-ed230c9c7e80` |
| 用途 | 高能量女孩日记📒 |
| 主要属性 | Name (title), Date (date), Tags (multi_select), 文件和媒体 (files) |

## 查询今日日记

```python
import subprocess, json

DATABASE_ID = "318cd9aa-41cc-8098-803e-ed230c9c7e80"
TODAY = "2026-06-17"  # ISO格式

cmd = [
    'curl', '-s', '-X', 'POST',
    f'https://api.notion.com/v1/databases/{DATABASE_ID}/query',
    '-H', 'Authorization: Bearer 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',
    '-H', 'Notion-Version: 2022-06-28',
    '-H', 'Content-Type: application/json',
    '-d', json.dumps({"filter": {"property": "Date", "date": {"equals": TODAY}}})
]
result = subprocess.run(cmd, capture_output=True, text=True)
page = json.loads(result.stdout)['results'][0]
page_id = page['id']
print(page_id)  # → 381cd9aa-41cc-81f1-abb3-ca9252a4767b
```

## 日记页面 block 结构（2026.6.17）

页面包含的 block 类型：
- `h1` / `h2` / `h3` — 分节标题
- `paragraph` — 正文段落
- `to_do` — 打卡项（含 `checked` boolean 字段）
- `bulleted_list_item` — 列表项
- `callout` — 高亮块
- `divider` — 分隔线
- `image` — 图片

### to_do 统计方法

```python
total_todos = len([b for b in blocks if b['type'] == 'to_do'])
done_todos  = len([b for b in blocks if b['type'] == 'to_do' and b.get('checked')])
completion_rate = f"{done_todos}/{total_todos} ({done_todos/total_todos*100:.0f}%)"
```

### 日期范围查找

可用 `starts_with` 或 `before`/`after` 组合：

```json
{
  "filter": {
    "property": "Date",
    "date": {
      "starts_with": "2026-06"
    }
  }
}
```

## 已知的日记页面

| 日期 | Page ID |
|------|---------|
| 2026.6.21 | `385cd9aa-41cc-818b-82d4-d965cbeece5e` |
| 2026.6.20 | `384cd9aa-41cc-81d0-9d49-e44895eb8982` |
| 2026.6.19 | `383cd9aa-41cc-8155-9312-91a7c02c4e45` |
| 2026.6.17 | `381cd9aa-41cc-81f1-abb3-ca9252a4767b` |
| 2026.6.16 | `380cd9aa-41cc-81c0-a7ef-d4b88e1ffd25` |
| 2026.6.15 | `37fcd9aa-41cc-8133-8a5e-c628117dc85b` |
