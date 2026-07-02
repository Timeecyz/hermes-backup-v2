# 微信公众号草稿推送脚本
# 用途：推送文章到草稿箱（封面图 + HTML正文）
# 验证：2026-06-24 成功推送「现金流」一文
# 凭证：AppID=wx37f93a23f90770b4, AppSecret=c5fc89db461f4de7d55b65091979ce66

import requests, json, urllib.request
from PIL import Image
import os

APPID = "wx37f93a23f90770b4"
APPSECRET = "c5fc89db461f4de7d55b65091979ce66"

def get_token():
    r = requests.get(
        'https://api.weixin.qq.com/cgi-bin/token',
        params={'grant_type': 'client_credential', 'appid': APPID, 'secret': APPSECRET, 'type': 'stable'},
        timeout=15
    )
    return r.json()['access_token']

def upload_cover_thumb(token, cover_url_or_path):
    """下载或读取封面图，PIL压缩后上传到永久素材，返回 XDSx... media_id"""
    if cover_url_or_path.startswith('http'):
        img_path = '/tmp/wx_cover.png'
        urllib.request.urlretrieve(cover_url_or_path, img_path)
    else:
        img_path = cover_url_or_path

    img = Image.open(img_path).convert('RGB')
    img.resize((900, 386), Image.LANCZOS).save('/tmp/wx_thumb.jpg', 'JPEG', quality=70, optimize=True)

    upload_url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={token}&type=image"
    boundary = "----FormBoundary7MA4YWxkTrZu0gW"
    with open("/tmp/wx_thumb.jpg", "rb") as f:
        img_data = f.read()
    header = (f"--{boundary}\r\n"
              f"Content-Disposition: form-data; name=\"media\"; filename=\"cover.jpg\"\r\n"
              f"Content-Type: image/jpeg\r\n\r\n").encode()
    footer = f"\r\n--{boundary}--\r\n".encode()
    body = header + img_data + footer

    req = urllib.request.Request(upload_url, data=body)
    req.add_header('Content-Type', 'multipart/form-data; boundary=' + boundary)
    result = json.loads(urllib.request.urlopen(req).read())
    return result['media_id']

def push_draft(token, title, author, digest, content_html, thumb_media_id):
    """
    字节限制：title + author 合计 ≤ 33字节
    安全组合：title≤27B + author≤6B（如"现金流"+"Claire"）
    或：title≤12B + author≤21B（如"存钱"+"环球经纪人Claire"）
    """
    article = {
        "title": title,
        "author": author,
        "digest": digest[:120],  # digest也有限制，截断到安全长度
        "content": content_html,
        "thumb_media_id": thumb_media_id,
        "need_open_comment": 1,
        "only_fans_can_comment": 0
    }
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}"
    r = requests.post(url, json={"articles": [article]}, timeout=15)
    return r.json()

# ========== 使用示例（今天现金流文章）==========
# token = get_token()
# thumb = upload_cover_thumb(token, "https://v3b.fal.media/files/b/0a9f8907/2ScLRGt7VfXwvOtD9TAXP_a0f4P4Iy.png")
# result = push_draft(token, "现金流", "Claire", "三位客户真实故事，现金流怎么让人安心", "<p>HTML...</p>", thumb)
# print(result)
