# 飞书文档 API 避坑记录

## DOCX API POST /blocks 返回 404（2026-06-17）

**现象**：创建文档成功（返回 document_id），但向 `/documents/{doc_token}/blocks` 或 `/documents/{doc_token}/blocks/children` 发送 POST 时返回 404。GET 操作全部正常。

**环境**：飞书自建应用 + tenant_access_token

**验证结果**：
- `GET /documents/{doc_id}` ✅
- `GET /documents/{doc_id}/blocks` ✅
- `POST /documents/{doc_id}/blocks` ❌ 404
- `POST /documents/{doc_id}/blocks/children` ❌ 404

**临时方案**：内容写本地 `.md` 文件，通过飞书消息附件发送。

**排查方向**：
1. 应用权限：确认开启了「允许使用云文档 API」
2. Token scopes：需携带 `docx:document:edit`
3. 尝试 Wiki 文档 API 作为替代
