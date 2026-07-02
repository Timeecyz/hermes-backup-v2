# 微信公众号草稿箱字段限制（已迁移）

> **已迁移至 `references/wechat-draft-api-encoding.md`**，本文件保留为重定向页。

## 快速结论

| 字段 | 限制 | 实测安全值 |
|------|------|-----------|
| title | ≤32 字节 | 中文≤10字 |
| author | ≤8 字节 | "Claire" |
| digest | ≤120 字节 | 中文≤33字 |

超限报 `errcode 45004`。

**解法**：先用短字段通过 → 推成功后去网页端手动改回正式内容。

详见 `references/wechat-draft-api-encoding.md`。