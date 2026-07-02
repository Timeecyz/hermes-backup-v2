# 飞书 Bitable API 参考（2026-06 更新）

## 快速判断

| 飞书链接格式 | 类型 | API 端点 |
|------------|------|---------|
| `/base/xxxxx` | 多维表格（Bitable） | `/bitable/v1/apps/{id}` |
| `/sheets/xxxxx` | 电子表格（Spreadsheet） | `/sheets/v3/spreadsheets/{id}` |

## Bitable API 基础

```bash
# 获取 tenant token
TOKEN=$(curl -s -X POST "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal" \
  -H "Content-Type: application/json" \
  -d '{"app_id": "cli_xxx", "app_secret": "xxx"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['tenant_access_token'])")

# 列出所有 tables
curl -s "https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables" \
  -H "Authorization: Bearer $TOKEN"

# 查询 records（含分页）
curl -s "https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records?page_size=500" \
  -H "Authorization: Bearer $TOKEN"
```

## 字段类型与写入格式（实测 ✅）

| 字段类型 | type 编号 | API 写入格式 | 示例 |
|---------|----------|------------|------|
| 单行文本 | 1 | `"field_name": "字符串"` | `"昵称": "陶妈"` |
| 单选 | 3 | `"field_name": "选项名"` | `"意向状态": "资源储备"` |
| 多选 | 4 | `"field_name": [{"name": "选项"}]` | |
| 日期 | 5 | `"field_name": 毫秒时间戳int` | `int(datetime.strptime("2026-06-19","%Y-%m-%d").timestamp()*1000)` |
| 数字 | 2 | `"field_name": 数字` | |
| 多行文本 | 1 | `"field_name": "字符串"` | |

**日期字段格式（重要）：**
- ❌ 错误：`"2026-06-19"` 字符串 → `DatetimeFieldConvFail`
- ❌ 错误：`[{"type": "date", "date": {"date": "2026-06-19"}}]` → `DatetimeFieldConvFail`
- ✅ 正确：`int(datetime.strptime("2026-06-19", "%Y-%m-%d").timestamp() * 1000)`

**单选/多选字段：**
- ✅ 直接写字符串：`"意向状态": "需求明确"`（不是数组）
- ❌ 数组包装会导致 `FieldConvFail`

## 记录更新：单条 PUT vs 批量 batch_update

**单条更新（可靠）：**
```python
url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records/{record_id}"
data = json.dumps({"fields": {"field": value}}).encode('utf-8')
req = urllib.request.Request(url, data=data, method='PUT')
# ⚠️ 用单条 PUT，batch_update 对日期字段仍报错
```

**批量更新（batch_update）：**
- 端点：`PUT /bitable/v1/apps/{app_id}/tables/{table_id}/records/batch_update`
- body：`{"records": [{"record_id": "...", "fields": {...}}, ...]}`
- ⚠️ 日期字段在 batch_update 里报 `DatetimeFieldConvFail`，只能逐条 PUT

## 已知坑

### 1. 批量创建时日期字段报 DatetimeFieldConvFail
`batch_create` 时日期字段报 `DatetimeFieldConvFail`。**解法**：先 batch_create 不含日期字段，再逐条 PUT 补日期（两次调用，间隔 0.3s 防限流）。

### 2. batch_update 报 RecordIdNotFound
batch_update 里 record_id 找不到但单条 PUT 能找到。**解法**：用单条 PUT 代替 batch_update。

### 3. 单选字段报 FieldConvFail（1254060）
写入单选字段前先读一条现有记录确认格式。确认单选直接给字符串即可。

### 4. 重复写入
batch_create 幂等性无法保证，重复调用会创建重复记录。**解法**：先查现有记录按 name 筛选确认不存在，或创建后立刻按 name 过滤删除重复。

### 5. 删除记录
- 端点：`DELETE /bitable/v1/apps/{app_id}/tables/{table_id}/records/{record_id}`
- body：无
- method：DELETE（不是 body 传 record_id）

## 已知 app_id（留余家族办公室）
- app_id: `cli_aa9abc638cf91bb4`
- app_secret: `2anV19EgpXL3r14ITxgoug2yatBn2eut`
- Bitable token: `WXghb4GgCa1NO1sydjIcNCpZn2g`

## Tables 列表（2026-06 实测）
| 表名 | table_id |
|------|----------|
| 客户总表 | tblSroifTqF6xJ6w |
| 经纪人及渠道信息表 | tblgynK5zoms92K4 |
| 跟进记录表 | tblfY4JRoO5vlWDF |
| 客户详细信息表 | tblxOdaFGe1i1j4L |
| Sheet1 | tblxBvnYuOXTgfnv |
| 陈依竹-2026年3月23日-香港保险客户资料 | tbljyeWyi0wPJXo7 |
| 经纪人查询表 | tblMtDEqMNRVf0c0 |
| 经纪人及渠道信息表 2 | tblguCyQsvxlA0r5 |

## 权限说明
自建应用需在飞书开放平台单独开通 `bitable:app` 权限（错误码 `99991672`）。
