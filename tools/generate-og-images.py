#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
澎湖期遇度假會館 (Kiwi Villa) - 專屬社群分享圖 (og-*.jpg) 批次產圖工具

沿用既有專屬分享圖（og-moses.jpg / og-rooms.jpg 等）之統一視覺規範：
- 尺寸：1200 x 630 JPEG（quality=95, subsampling=0，避免 LINE／FB 對 WebP 縮圖支援不穩）
- 配色：米白底 #F9F7F3、深海藍 #162431、暖古銅金 #8E704B／#806340、灰藍副字 #5A6B7C
- 字體：英文主標採 Cormorant Garamond（Regular＋Italic），中文採系統思源黑體／微軟正黑體

執行方式（優先使用 uv，不污染系統 Python 環境）：
    uv run --with pillow python tools/generate-og-images.py
"""

import os
import pathlib
import sys
import tempfile
import urllib.request
from PIL import Image, ImageDraw, ImageFont

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

W, H = 1200, 630
BG = (249, 247, 243)           # #F9F7F3
OCEAN = (22, 36, 49)           # #162431
TEXT_LIGHT = (90, 107, 124)    # #5A6B7C
ACCENT = (142, 112, 75)        # #8E704B
ACCENT_TEXT = (128, 99, 64)    # #806340
DIVIDER = (218, 211, 198)      # 細分隔線

FONT_URLS = {
    "CormorantGaramond-Regular.ttf": (
        "https://github.com/google/fonts/raw/main/ofl/cormorantgaramond/static/CormorantGaramond-Regular.ttf",
        "https://github.com/CatharsisFonts/Cormorant/raw/master/fonts/ttf/CormorantGaramond-Regular.ttf",
    ),
    "CormorantGaramond-Italic.ttf": (
        "https://github.com/google/fonts/raw/main/ofl/cormorantgaramond/static/CormorantGaramond-Italic.ttf",
        "https://github.com/CatharsisFonts/Cormorant/raw/master/fonts/ttf/CormorantGaramond-Italic.ttf",
    ),
}

PAGES = [
    {
        "slug": "fireworks",
        "kicker": "2027 澎湖花火節",
        "en_main": "Fireworks",
        "en_accent": "Guide",
        "subtitle": "5/3–7/1 全 18 場時刻表 ｜ 觀賞點與避塞車",
    },
    {
        "slug": "private-villa",
        "kicker": "專屬包棟方案",
        "en_main": "Private",
        "en_accent": "Villa",
        "subtitle": "15–25 人質感包棟 ｜ 9 間陽台房・電梯與戲水池",
    },
    {
        "slug": "guides",
        "kicker": "澎湖旅遊攻略",
        "en_main": "Penghu",
        "en_accent": "Guides",
        "subtitle": "摩西分海 ・ 花火節 ・ 租車價目 ・ 伴手禮 ・ 玩法體驗",
    },
    {
        "slug": "car-rental",
        "kicker": "澎湖配合車行租車",
        "en_main": "Penghu",
        "en_accent": "Rental",
        "subtitle": "2027 汽機車價目表 ｜ 機場碼頭免費接駁送行李",
    },
    {
        "slug": "souvenirs",
        "kicker": "澎湖伴手禮攻略",
        "en_main": "Penghu",
        "en_accent": "Souvenirs",
        "subtitle": "三大品類挑法 ｜ 登機托運與住客名產代訂",
    },
    {
        "slug": "experiences",
        "kicker": "澎湖玩法體驗",
        "en_main": "Penghu",
        "en_accent": "Experiences",
        "subtitle": "跳島 ・ 水上活動 ・ 親子與花火船在地精選",
    },
]


def ensure_cormorant_fonts() -> tuple[str, str]:
    cache_dir = pathlib.Path(tempfile.gettempdir()) / "kiwi-villa-og-fonts"
    cache_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for fname, urls in FONT_URLS.items():
        dst = cache_dir / fname
        if not dst.is_file() or dst.stat().st_size < 10_000:
            last_err = None
            for url in urls:
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=20) as resp:
                        dst.write_bytes(resp.read())
                    break
                except Exception as exc:
                    last_err = exc
            if not dst.is_file() or dst.stat().st_size < 10_000:
                raise RuntimeError(f"無法下載字體 {fname}: {last_err}")
        paths[fname] = str(dst)
    return paths["CormorantGaramond-Regular.ttf"], paths["CormorantGaramond-Italic.ttf"]


def find_zh_font() -> str:
    candidates = [
        r"C:\Windows\Fonts\msjh.ttc",
        r"C:\Windows\Fonts\NotoSansTC-VF.ttf",
        r"C:\Windows\Fonts\msjhl.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise RuntimeError("找不到可用的繁體中文字體（需微軟正黑體或思源黑體）")


def draw_tracked_centered(draw: ImageDraw.ImageDraw, y: int, text: str, font, fill, tracking: float) -> None:
    """以固定字距置中繪製單行文字（支援中英文與標點）。"""
    chars = list(text)
    advances = [draw.textlength(ch, font=font) for ch in chars]
    total_w = sum(advances) + tracking * max(0, len(chars) - 1)
    x = (W - total_w) / 2.0
    for ch, adv in zip(chars, advances):
        draw.text((x, y), ch, font=font, fill=fill)
        x += adv + tracking


def render_og(item: dict, f_en_reg: str, f_en_it: str, f_zh: str, out_path: pathlib.Path) -> None:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # 1. 頂部中文小標（對齊既有 og-moses / og-rooms：y≈155）
    font_kicker = ImageFont.truetype(f_zh, 30)
    draw_tracked_centered(draw, 152, item["kicker"], font_kicker, TEXT_LIGHT, tracking=10)

    # 2. 中央雙色英文大標（左側深海藍正體 + 右側古銅金斜體，過長自動微縮字級）
    en_size = 104
    while en_size >= 76:
        font_main = ImageFont.truetype(f_en_reg, en_size)
        font_acc = ImageFont.truetype(f_en_it, en_size)
        w_main = draw.textlength(item["en_main"] + " ", font=font_main)
        w_acc = draw.textlength(item["en_accent"], font=font_acc)
        if w_main + w_acc <= W - 140:
            break
        en_size -= 4
    total_en_w = w_main + w_acc
    x0 = (W - total_en_w) / 2.0
    y_en = 258 + int((104 - en_size) * 0.45)
    draw.text((x0, y_en), item["en_main"] + " ", font=font_main, fill=OCEAN)
    draw.text((x0 + w_main, y_en), item["en_accent"], font=font_acc, fill=ACCENT)

    # 3. 副標題（對齊既有 y≈420）
    sub_size = 26
    font_sub = ImageFont.truetype(f_zh, sub_size)
    draw_tracked_centered(draw, 418, item["subtitle"], font_sub, OCEAN, tracking=4.5)

    # 4. 細分隔線（y=519）
    draw.line([(W // 2 - 42, 519), (W // 2 + 42, 519)], fill=DIVIDER, width=1)

    # 5. 底部官網網址（y≈542）
    font_url = ImageFont.truetype(f_zh, 21)
    draw_tracked_centered(draw, 540, "www.kiwi-villa.com", font_url, ACCENT_TEXT, tracking=4.5)

    img.save(out_path, format="JPEG", quality=95, subsampling=0, optimize=True)


def main() -> None:
    workspace = pathlib.Path(__file__).resolve().parent.parent
    assets_dir = workspace / "public" / "assets"
    f_en_reg, f_en_it = ensure_cormorant_fonts()
    f_zh = find_zh_font()
    print(f"使用字體：EN={pathlib.Path(f_en_reg).name}, ZH={pathlib.Path(f_zh).name}")

    for item in PAGES:
        out_path = assets_dir / f"og-{item['slug']}.jpg"
        render_og(item, f_en_reg, f_en_it, f_zh, out_path)
        print(f"✅ 已產出 {out_path.name} ({out_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
