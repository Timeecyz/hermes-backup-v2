# PIL 中文封面图生成（2026-07-02 验证）

## 字体路径（系统内置，无需安装）

```
/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc   # 中文衬线
/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc      # 中文无衬线
/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf   # 英文斜体
/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf   # 英文无衬线
```

> 注意：hermes-agent venv 的 Python 无 pip，禁止 pip install。用系统 `/usr/bin/python3`。

## 知识分子干净风 v3 配色

| Token | RGB | Hex | 用途 |
|-------|-----|-----|------|
| PAPER | (234,229,216) | #EAE5D8 | 暖米背景 |
| INK | (26,26,26) | #1A1A1A | 深炭灰文字 |
| MUTED | (130,120,110) | #82786E | 灰调辅助 |
| ACCENT | (46,107,79) | #2E6B4F | 墨绿点缀 |

## 核心参数（实测）

```python
FONT_ZH_SERIF  = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc'
FONT_ZH_SANS   = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FONT_EN_ITALIC = '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
FONT_EN_SANS   = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'

PAPER   = (234, 229, 216)
INK     = (26, 26, 26)
MUTED   = (130, 120, 110)
ACCENT  = (46, 107, 79)
```

## 智能断行函数

```python
def get_quote_lines(text, font_path, size, max_w):
    font = ImageFont.FreeTypeFont(font_path, size=size)
    img_d = Image.new('RGB', (10, 10), PAPER)
    draw = ImageDraw.Draw(img_d)
    lines, current = [], ''
    for char in text:
        test = current + char
        if draw.textbbox((0,0), test, font=font)[2] <= max_w:
            current = test
        else:
            if current: lines.append(current)
            current = char
    if current: lines.append(current)
    return lines
```

## 金句卡片 3:4 模板

```python
from PIL import Image, ImageDraw, ImageFont

def draw_card_v3(size, kicker, kicker_en, quote_lines, source, output_name,
                 brand_left='', brand_right=''):
    w, h = size
    img = Image.new('RGB', (w, h), PAPER)
    draw = ImageDraw.Draw(img)

    font_kicker = ImageFont.FreeTypeFont(FONT_ZH_SANS, 22)
    font_quote  = ImageFont.FreeTypeFont(FONT_ZH_SERIF, 52)
    font_source = ImageFont.FreeTypeFont(FONT_EN_SANS, 18)
    font_brand  = ImageFont.FreeTypeFont(FONT_ZH_SANS, 20)

    pad_x = 80
    max_text_w = w - pad_x * 2

    # 顶部细线
    draw.rectangle([(0, 0), (w, 3)], fill=ACCENT)

    # kicker
    y = 56
    draw.text((pad_x, y), kicker, font=font_kicker, fill=MUTED)
    bbox = draw.textbbox((0,0), kicker, font=font_kicker)
    kicker_w = bbox[2] - bbox[0]
    draw.rectangle([(pad_x, y+30), (pad_x + min(kicker_w, 200), y+32)], fill=ACCENT)

    # 英文 kicker
    if kicker_en:
        en_x = pad_x + kicker_w + 20
        draw.text((en_x, y), kicker_en,
                  font=ImageFont.FreeTypeFont(FONT_EN_ITALIC, 20), fill=MUTED)

    # 金句
    y = 130
    for line in quote_lines:
        draw.text((pad_x, y), line, font=font_quote, fill=INK)
        bbox = draw.textbbox((0,0), line, font=font_quote)
        y += int((bbox[3] - bbox[1]) * 1.75)

    # 来源线
    y += 10
    draw.rectangle([(pad_x, y), (pad_x + 80, y + 2)], fill=ACCENT)
    y += 16
    draw.text((pad_x, y), source, font=font_source, fill=MUTED)

    # 底部细线
    draw.rectangle([(0, h - 3), (w, h)], fill=ACCENT)

    # 品牌栏
    if brand_left or brand_right:
        bar_h = 70
        draw.rectangle([(0, h-bar_h-3), (w, h-bar_h)], fill=(240,235,225))
        draw.rectangle([(0, h-bar_h), (w, h-bar_h+1)], fill=ACCENT)
        if brand_left:
            draw.text((pad_x, h-bar_h+22), brand_left, font=font_brand, fill=INK)
        if brand_right:
            bbox = draw.textbbox((0,0), brand_right, font=font_brand)
            rw = bbox[2] - bbox[0]
            draw.text((w-pad_x-rw, h-bar_h+22), brand_right, font=font_brand, fill=MUTED)

    img.save(output_name)
    print(f'✓ {output_name}')
```

## 封面生成规格

| 件 | 尺寸 | viewport |
|----|------|---------|
| 21:9 主封面 | 2100×900 | 2100, 900 |
| 1:1 方封面 | 1080×1080 | 1080, 1080 |
| 金句卡片 | 1080×1440 | 1080, 1440 |

## VLM 验证（MiniMax VLM）

```python
import urllib.request, json, base64

def vlm_verify(image_path, question):
    with open(image_path, 'rb') as f:
        img_b64 = base64.b64encode(f.read()).decode()
    payload = {"prompt": question, "image_url": f"data:image/png;base64,{img_b64}"}
    req = urllib.request.Request(
        "https://api.minimaxi.com/v1/coding_plan/vlm",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer sk-cp-PD2c-39pNHfEpsgebr_24dER4BDalzJnbvVdF3Rhr581HdITO3X9CWd5mMmpvne3I_kNR4uFefbYhiwamhDauSAslren7d_2LQ2jzJSu0apzT3YWoO-OxRw"}
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = json.loads(resp.read())
        return raw.get('content', raw.get('base_resp', str(raw)))
```

## 已知坑

1. **draw.rectangle 坐标顺序**：x2/y2 必须 >= x1/y1，禁止负坐标
2. **quote_font_size=52，quote_max_width=900** — 字号偏大或宽度偏紧会导致短句被错误拆行
3. **PNG 无损压缩**：`quality` 参数对 PNG 无效；压缩到 64KB 以下需 `convert('RGB')` + 缩小尺寸
