#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
公众号草稿箱发布助手
用于将保险测评文章以草稿形式推送至微信公众号
⚠️ 只添加草稿，不发布，不删除已有草稿
"""

import json
import sys
import os
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime

# =============================================================
# 配置区（首次使用请填写）
# =============================================================
# 可通过环境变量设置，或直接修改此处
APPID = os.environ.get("WX_APPID", "")
SECRET = os.environ.get("WX_SECRET", "")
# =============================================================


def get_access_token(appid: str, secret: str) -> str:
    """获取公众号 access_token"""
    url = (
        f"https://api.weixin.qq.com/cgi-bin/token"
        f"?grant_type=client_credential&appid={appid}&secret={secret}"
    )
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        raise RuntimeError(f"获取 access_token 失败：{e}")

    if "access_token" not in data:
        raise RuntimeError(f"access_token 获取失败，返回：{data}")
    return data["access_token"]


def upload_thumb_image(access_token: str, image_path: str) -> str:
    """
    上传永久素材封面图，返回 media_id
    ⚠️ 需要 PNG/JPG，宽900 × 高383（公众号封面标准）
    """
    url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={access_token}&type=image"

    boundary = "WxUploadBoundary"
    filename = os.path.basename(image_path)

    with open(image_path, "rb") as f:
        image_data = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="media"; filename="{filename}"\r\n'
        f"Content-Type: image/jpeg\r\n\r\n"
    ).encode("utf-8") + image_data + f"\r\n--{boundary}--\r\n".encode("utf-8")

    req = urllib.request.Request(url, data=body)
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        raise RuntimeError(f"上传封面图失败：{e}")

    if "media_id" not in result:
        raise RuntimeError(f"上传封面图失败，返回：{result}")

    return result["media_id"]


def add_draft(
    access_token: str,
    title: str,
    html_content: str,
    thumb_media_id: str,
    digest: str = "",
    need_comment: int = 1,
) -> str:
    """
    添加草稿（不发布）
    返回 media_id（草稿ID）
    """
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={access_token}"

    # 摘要默认取正文前120字
    if not digest:
        import re
        clean = re.sub(r"<[^>]+>", "", html_content)
        digest = clean[:120].strip()

    payload = {
        "articles": [
            {
                "title": title,
                "thumb_media_id": thumb_media_id,
                "author": "",
                "digest": digest,
                "show_cover_pic": 1,
                "content": html_content,
                "content_source_url": "",
                "need_open_comment": need_comment,
                "only_fans_can_comment": 0,
            }
        ]
    }

    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=body)
    req.add_header("Content-Type", "application/json; charset=utf-8")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        raise RuntimeError(f"添加草稿失败：{e}")

    if result.get("errcode", 0) != 0:
        raise RuntimeError(f"添加草稿失败，返回：{result}")

    return result.get("media_id", "unknown")


def markdown_to_wx_html(markdown_text: str, theme_color: str = "#E64B35") -> str:
    """
    将 Markdown 转换为适配微信公众号的 HTML（带内联样式）
    支持：标题/加粗/列表/表格/引用块/emoji
    """
    import re

    lines = markdown_text.split("\n")
    html_lines = []
    in_table = False
    table_header_done = False
    in_code_block = False

    style_body = "font-family:'PingFang SC','Microsoft YaHei',sans-serif;font-size:16px;line-height:1.8;color:#333;max-width:100%;"
    style_h2 = f"font-size:18px;font-weight:bold;color:{theme_color};border-left:4px solid {theme_color};padding-left:8px;margin:20px 0 10px;"
    style_h3 = "font-size:16px;font-weight:bold;color:#333;margin:16px 0 8px;"
    style_p = "margin:8px 0;line-height:1.8;"
    style_table = "width:100%;border-collapse:collapse;margin:12px 0;font-size:14px;"
    style_th = f"background:{theme_color};color:#fff;padding:8px 10px;text-align:center;border:1px solid #ddd;"
    style_td = "padding:7px 10px;border:1px solid #eee;text-align:center;"
    style_blockquote = f"background:#FFF8F0;border-left:4px solid {theme_color};padding:10px 14px;margin:10px 0;color:#666;font-size:14px;"
    style_code = "background:#F5F5F5;padding:2px 6px;border-radius:3px;font-size:13px;color:#E64B35;"
    style_risk = "background:#FFF3F3;border-left:4px solid #E64B35;padding:10px 14px;margin:12px 0;font-size:14px;color:#666;"
    style_tip = "background:#FFF8E7;border-left:4px solid #FF7A00;padding:10px 14px;margin:12px 0;font-size:14px;color:#666;"

    i = 0
    while i < len(lines):
        line = lines[i]

        # 代码块
        if line.startswith("```"):
            in_code_block = not in_code_block
            if in_code_block:
                html_lines.append('<pre style="background:#F5F5F5;padding:12px;border-radius:4px;font-size:13px;overflow-x:auto;margin:10px 0;">')
            else:
                html_lines.append("</pre>")
            i += 1
            continue

        if in_code_block:
            html_lines.append(f"<code>{line}</code>\n")
            i += 1
            continue

        # 表格
        if line.startswith("|"):
            if not in_table:
                in_table = True
                table_header_done = False
                html_lines.append(f'<table style="{style_table}">')

            cells = [c.strip() for c in line.strip("|").split("|")]

            # 跳过分隔行（|---|---|）
            if all(re.match(r"^[-: ]+$", c) for c in cells):
                table_header_done = True
                i += 1
                continue

            if not table_header_done:
                row_html = "".join(f'<th style="{style_th}">{c}</th>' for c in cells)
                html_lines.append(f"<tr>{row_html}</tr>")
            else:
                row_html = "".join(f'<td style="{style_td}">{c}</td>' for c in cells)
                html_lines.append(f"<tr>{row_html}</tr>")
            i += 1
            continue
        else:
            if in_table:
                html_lines.append("</table>")
                in_table = False
                table_header_done = False

        # 标题
        if line.startswith("### "):
            text = line[4:].strip()
            html_lines.append(f'<h3 style="{style_h3}">{text}</h3>')
        elif line.startswith("## "):
            text = line[3:].strip()
            html_lines.append(f'<h2 style="{style_h2}">{text}</h2>')
        elif line.startswith("# "):
            text = line[2:].strip()
            html_lines.append(f'<h1 style="font-size:22px;font-weight:bold;color:{theme_color};text-align:center;margin:16px 0;">{text}</h1>')

        # 风险提示块（⚠️ 开头）
        elif line.startswith("⚠️"):
            html_lines.append(f'<div style="{style_risk}">{_inline_format(line, style_code)}</div>')

        # 小贴士（💡 开头）
        elif line.startswith("💡"):
            html_lines.append(f'<div style="{style_tip}">{_inline_format(line, style_code)}</div>')

        # 引用
        elif line.startswith("> "):
            text = line[2:].strip()
            html_lines.append(f'<blockquote style="{style_blockquote}">{_inline_format(text, style_code)}</blockquote>')

        # 列表
        elif re.match(r"^[-*] ", line):
            text = line[2:].strip()
            html_lines.append(f'<p style="{style_p}">· {_inline_format(text, style_code)}</p>')
        elif re.match(r"^\d+\. ", line):
            text = re.sub(r"^\d+\. ", "", line).strip()
            html_lines.append(f'<p style="{style_p}">· {_inline_format(text, style_code)}</p>')

        # 分割线
        elif line.strip() in ("---", "***", "==="):
            html_lines.append('<hr style="border:none;border-top:1px solid #eee;margin:16px 0;">')

        # 空行
        elif line.strip() == "":
            html_lines.append('<br>')

        # 普通段落
        else:
            if line.strip():
                html_lines.append(f'<p style="{style_p}">{_inline_format(line, style_code)}</p>')

        i += 1

    if in_table:
        html_lines.append("</table>")

    full_html = "\n".join(html_lines)
    return f'<div style="{style_body}">{full_html}</div>'


def _inline_format(text: str, style_code: str) -> str:
    """处理行内格式：**加粗**、`代码`"""
    import re
    # 加粗
    text = re.sub(r"\*\*(.+?)\*\*", r'<strong style="font-weight:bold;">\1</strong>', text)
    # 行内代码
    text = re.sub(r"`(.+?)`", f'<code style="{style_code}">\\1</code>', text)
    return text


def publish_to_draft(
    title: str,
    markdown_or_html: str,
    cover_image_path: str,
    theme_color: str = "#E64B35",
    appid: str = "",
    secret: str = "",
    is_html: bool = False,
) -> dict:
    """
    主函数：将文章发布为草稿
    
    Args:
        title: 文章标题
        markdown_or_html: 文章正文（Markdown 或 HTML）
        cover_image_path: 封面图本地路径
        theme_color: 品类主题色（默认重疾险暖红）
        appid: 公众号 AppID（可选，默认读环境变量）
        secret: 公众号 AppSecret（可选，默认读环境变量）
        is_html: 正文是否已经是 HTML（默认 False，自动转换）
    
    Returns:
        dict: {success, draft_media_id, message}
    """
    _appid = appid or APPID
    _secret = secret or SECRET

    if not _appid or not _secret:
        return {
            "success": False,
            "message": "请先配置 AppID 和 AppSecret（环境变量 WX_APPID / WX_SECRET，或直接传参）",
        }

    try:
        print("[1/4] 获取 access_token...")
        token = get_access_token(_appid, _secret)

        print("[2/4] 上传封面图...")
        media_id = upload_thumb_image(token, cover_image_path)

        print("[3/4] 转换文章格式...")
        if is_html:
            html_content = markdown_or_html
        else:
            html_content = markdown_to_wx_html(markdown_or_html, theme_color)

        print("[4/4] 添加草稿...")
        draft_id = add_draft(token, title, html_content, media_id)

        return {
            "success": True,
            "draft_media_id": draft_id,
            "message": f"✅ 草稿已添加！请在公众号后台「内容与互动 → 草稿箱」中确认，手动审核后推送。\n草稿ID：{draft_id}",
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"❌ 发布失败：{str(e)}",
        }


# =============================================================
# 命令行调用入口（供 skill 直接调用）
# =============================================================
if __name__ == "__main__":
    """
    用法：
    python publish_draft.py \
        --title "2026最新重疾险榜单" \
        --content-file article.md \
        --cover cover.jpg \
        --color "#E64B35"
    """
    import argparse

    parser = argparse.ArgumentParser(description="发布文章至公众号草稿箱")
    parser.add_argument("--title", required=True, help="文章标题")
    parser.add_argument("--content-file", required=True, help="正文文件路径（Markdown 或 HTML）")
    parser.add_argument("--cover", required=True, help="封面图路径（900×383 JPG/PNG）")
    parser.add_argument("--color", default="#E64B35", help="主题色（品类对应色）")
    parser.add_argument("--appid", default="", help="AppID（可选）")
    parser.add_argument("--secret", default="", help="AppSecret（可选）")
    parser.add_argument("--html", action="store_true", help="正文已是 HTML 格式，跳过转换")
    args = parser.parse_args()

    with open(args.content_file, "r", encoding="utf-8") as f:
        content = f.read()

    result = publish_to_draft(
        title=args.title,
        markdown_or_html=content,
        cover_image_path=args.cover,
        theme_color=args.color,
        appid=args.appid,
        secret=args.secret,
        is_html=args.html,
    )

    print(result["message"])
    sys.exit(0 if result["success"] else 1)