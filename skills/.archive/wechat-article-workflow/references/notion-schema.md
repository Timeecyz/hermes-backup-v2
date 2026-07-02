# Notion 数据库字段速查

## 「不躺平的钱」内容库
数据库ID：`34acd9aa-41cc-818f-aae0-c6ce9e77036f`

| UI显示名 | API字段名 | 类型 |
|---------|---------|------|
| 名称 | `名称` | title |
| 状态 | `状态` | select |
| 发布日期 | `发布日期` | date |
| 类型 | `类型` | select |
| 网址 | `网址` | url |

> ⚠️ 踩坑记录：传 `标题/序号/日期/平台` 全部报 `validation_error`，实际字段名是 `名称/状态/发布日期/类型`。

## 蛮子日记 / Quick Notes
数据库ID：`318cd9aa-41cc-80a2-a014-f82b2e49a671`

## 读书+播客+课程学习笔记
数据库ID：`349cd9aa-41cc-8017-a0f9-ff07a4a76b7d`

**字段映射（实测有效，2026-06-11）**：

| UI显示名 | API字段名 | 类型 |
|---------|---------|------|
| 文档-命名规则-期数.播客/书籍名字.节目名称.摘抄 | `title` | title |
| Tags | `Tags` | multi_select |
| 网址 | `网址` | url |
| 类别 | `类别` | multi_select |
| 领域 | `领域` | multi_select |

> ⚠️ 该库标题字段名是 `文档-命名规则-期数.播客/书籍名字.节目名称.摘抄`，不是"名称"也不是"标题"，创建页面时必须用此字段名。

**Block写入规则**：
- 方法：`PATCH`（不是POST）
- URL：`/v1/blocks/{page_id}/children`（page_id带连字符）
- Body：`{"children": [...blocks]}`
- 每个paragraph block格式：
  ```json
  {
    "object": "block",
    "type": "paragraph",
    "paragraph": {
      "rich_text": [{"type": "text", "text": {"content": "段落内容"}}]
    }
  }
  ```

## 蛮子方法库
数据库ID：`372cd9aa-41cc-81cb-80c2-dd0d1c634bb7`

## 每日财经资讯存储
数据库ID：`35ccd9aa-41cc-80f2-b550e111aeceb6bd`