#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
澎湖期遇度假會館 (Kiwi Villa) - 網站完整性自動化驗證工具
每一頁：
1. 所有 HTML 檔案閉合完整性 (</body></html>)
2. 所有 JSON-LD 結構化資料合法性 (json.loads)
3. og:image / twitter:image 副檔名守則 (不可使用 webp) 且本站圖檔必須存在
4. <img> 的 src / srcset 與本機 <link rel="stylesheet"> 指到的檔案都存在
5. 沒有 Font Awesome 圖示標籤（2026-11 起圖示改內嵌 SVG，<i class="fas ..."> 不會顯示）
全站：
6. 14 個內容頁的共用區塊一致（頂部導覽、全螢幕選單、頁尾、手機浮動列、GA4 點擊追蹤），
   且全數引入 /assets/common.css（內含 .icon、.fullscreen-menu.open、html.menu-open、body.menu-open nav）
7. 每個網頁路徑在 _headers 都有 Cache-Control
8. 站內連結都對得到檔案、_redirects 或頁內的 id
9. sitemap.xml 的 lastmod 不早於該頁最後一次 commit（需要完整 git 歷史；淺層 clone 會略過）
10. 房型價格一致（平日起價；房型卡若另標旺季起價，llms.txt 也要一樣）：房型頁 ↔ 房型一覽、首頁房型卡、llms.txt
11. FAQ 正文 ↔ FAQPage JSON-LD 題數與標題一致性檢核
12. 全站核心事實與禁用錯字稽核（防止舊電話、錯路線、舊時間與錯別字回流）
"""

import sys
import os
import glob
import re
import json
import subprocess
from urllib.parse import unquote

# 避免 Windows 主控台 cp950 編碼輸出問題
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

SHARED_PAGES = [
    'index', 'intro', 'rooms', 'private-villa', 'location', 'reviews',
    'guides', 'moses', 'fireworks', 'car-rental', 'souvenirs', 'experiences', 'faq', 'policy'
]

SUBPAGE_CSS_PAGES = [
    'private-villa', 'guides', 'fireworks', 'car-rental', 'souvenirs', 'experiences'
]

# 全站事實防回流禁用規則（正規表示式, 說明）
BANNED_PATTERNS = [
    (r'0966-?786-?777', '舊電話號碼（正確應為 0933-636-373）'),
    (r'201\s*縣道', '機場路線誤植（正確應為 204 縣道）'),
    (r'203\s*縣道', '奎壁山路線誤植（正確應為 202 縣道接澎 14 鄉道）'),
    (r'榴蓮', '錯別字（正確應為「榴槤」）'),
    (r'布草', '非台灣慣用語（應改為「寢具」）'),
    (r'早出出海', '錯別字（應為「早班出海」）'),
    (r'便利店', '非台灣慣用語（應為「便利商店」）'),
    (r'雙層真空', '規格誤植（應為「雙層中空」）'),
    (r'法國\s*Mimare', '品牌全名不完整（應為「法國密碼 Mimare」）'),
    (r'22:00\s*後請放低音量', '安靜時間與全站規範衝突（應統一為 23:00）'),
    (r'渡假', '字詞未統一（全站統一用「度假」）'),
    (r'0~12歲', '12 歲加人邊界模糊（應為「未滿 12 歲（0–11 歲）」）'),
    (r'超過12歲', '12 歲加床邊界模糊（應為「滿 12 歲（含）以上」）'),
    # 合作車行隱私防線：全站僅稱「期遇配合車行」並統一透過期遇官方 LINE 預約，絕不公開車行名稱與聯絡電話
    (r'皇威|帝威|HUANG-?WEI|DI\s*WEI', '禁止公開合作車行名稱（全站統一稱「期遇配合車行」）'),
    (r'922\s*-?\s*8881|921\s*-?\s*5952|921\s*-?\s*9959|0903\s*-?\s*001\s*-?\s*376|0967\s*-?\s*181\s*-?\s*853|0967\s*-?\s*026\s*-?\s*991|0989\s*-?\s*929\s*-?\s*859', '禁止公開合作車行聯絡電話（統一由期遇官方 LINE 協助預約）'),
]


def read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def verify_site():
    workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    public_dir = os.path.join(workspace_dir, "public")
    html_files = sorted(glob.glob(os.path.join(public_dir, "*.html"))) or sorted(glob.glob(os.path.join(workspace_dir, "*.html")))

    if not html_files:
        print("❌ 未找到任何 HTML 檔案！")
        return False

    common_css_path = os.path.join(public_dir, "assets", "common.css")
    common_css_text = read(common_css_path) if os.path.isfile(common_css_path) else ""

    has_error = False
    print(f"🔍 開始驗證 {len(html_files)} 個 HTML 檔案的完整性...\n")

    for filepath in html_files:
        filename = os.path.basename(filepath)
        errors = []

        content = read(filepath)

        # 1. 檢查結尾閉合
        stripped = content.rstrip()
        if not (stripped.endswith("</html>") and "</body>" in content):
            errors.append("檔案未正常閉合 (缺少 </body> 或 </html>，可能遭到意外截斷)")

        # 2. 檢查 JSON-LD
        json_ld_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', content, re.S)
        for idx, block in enumerate(json_ld_blocks, start=1):
            try:
                json.loads(block)
            except json.JSONDecodeError as e:
                errors.append(f"JSON-LD 區塊 #{idx} 格式無效 ({e})")

        # 3. 檢查 og:image / twitter:image（不可 WebP，且本站圖片檔必須存在）
        og_images = re.findall(r'<meta\s+property=["\']og:image["\']\s+content=["\']([^"\']+)["\']', content, re.I)
        og_images += re.findall(r'<meta\s+name=["\']twitter:image["\']\s+content=["\']([^"\']+)["\']', content, re.I)
        for img_url in og_images:
            if img_url.lower().endswith(".webp"):
                errors.append(f"社群分享圖不可使用 WebP 格式 ({img_url})")
            m_local = re.match(r'^https://www\.kiwi-villa\.com/([^?#]+)', img_url, re.I)
            if m_local:
                rel_path = unquote(m_local.group(1))
                if not os.path.isfile(os.path.join(public_dir, rel_path)):
                    errors.append(f"社群分享圖檔不存在 ({rel_path})")

        # 4. 檢查 <img> src/srcset 與本機 <link rel="stylesheet"> 檔案都存在
        missing = []
        for tag in re.findall(r'<img\b[^>]*>', content, re.I):
            urls = re.findall(r'\ssrc=["\']([^"\']+)["\']', tag, re.I)
            for srcset in re.findall(r'\ssrcset=["\']([^"\']+)["\']', tag, re.I):
                urls += [c.split()[0] for c in srcset.split(',') if c.strip()]
            for url in urls:
                if re.match(r'(?:[a-z][a-z0-9+.-]*:|//)', url, re.I) or '${' in url or '{{' in url:
                    continue
                path = unquote(url.split('#')[0].split('?')[0])
                if not os.path.isfile(os.path.join(os.path.dirname(filepath), path.lstrip('/'))) and path not in missing:
                    missing.append(path)
        for path in missing:
            errors.append(f"圖片檔不存在 ({path})")

        for css_href in re.findall(r'<link\b[^>]*rel=["\']stylesheet["\'][^>]*href=["\']([^"\']+)["\']', content, re.I):
            if re.match(r'(?:[a-z][a-z0-9+.-]*:|//)', css_href, re.I):
                continue
            cpath = unquote(css_href.split('#')[0].split('?')[0])
            if not os.path.isfile(os.path.join(public_dir, cpath.lstrip('/'))):
                errors.append(f"外部樣式檔不存在 ({cpath})")

        # 5. Font Awesome 已移除：圖示須用內嵌 SVG，且 .icon 樣式須存在於本頁或 common.css
        if re.search(r'<i\s+class="(?:fas|fab|far|fa|fa-solid|fa-brands|fa-regular)\b', content):
            errors.append('找到 Font Awesome 圖示標籤 <i class="fa...">：2026-11 起已改內嵌 SVG，這種寫法不會顯示')
        uses_common = bool(re.search(r'href=["\']/assets/common\.css(?:\?[^"\']*)?["\']', content))
        has_icon_css = bool(re.search(r'\.icon\s*\{', content)) or (uses_common and bool(re.search(r'\.icon\s*\{', common_css_text)))
        if '<svg class="icon' in content and not has_icon_css:
            errors.append('頁面用了 <svg class="icon">，但本頁與 common.css 都沒有 .icon 樣式（圖示會變得很大）')

        if errors:
            has_error = True
            print(f"❌ [{filename}] 發現 {len(errors)} 個問題:")
            for err in errors:
                print(f"    - {err}")
        else:
            print(f"✅ [{filename}] 檢查通過 (JSON-LD: {len(json_ld_blocks)} 段)")

    print("-" * 50)
    site_errors = verify_sitewide(workspace_dir)
    if site_errors:
        has_error = True
        print(f"❌ [全站] 發現 {len(site_errors)} 個問題:")
        for err in site_errors:
            print(f"    - {err}")
    else:
        print("✅ [全站] 共用區塊、共用樣式、快取標頭、站內連結、sitemap、房型價格、FAQ 同步與事實稽核全數通過")

    print("-" * 50)
    if has_error:
        print("💥 驗證失敗！請修復上述錯誤後再進行 commit 或部署。")
        return False
    else:
        print("🎉 所有 HTML 檔案完整性與語法驗證通過！")
        return True


def _norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def _strip_html_comments(s):
    """移除 HTML 註解，避免被註解隱藏的舊內容干擾連結與房型檢查。"""
    return re.sub(r'<!--.*?-->', '', s, flags=re.S)


def _shared_blocks(content):
    pats = {
        '頂部導覽列': r'<!-- NAV_ACTIONS:BEGIN -->.*?<!-- NAV_ACTIONS:END -->',
        '全螢幕選單': r'<!-- FULLSCREEN_MENU:BEGIN -->.*?<!-- FULLSCREEN_MENU:END -->',
        '頁尾': r'<footer>.*?</footer>',
        '手機浮動列': r'<div class="mobile-cta-bar".*?</div>',
        'GA4 點擊追蹤': r'<script>\s*// 轉換追蹤（GA4 事件）.*?</script>',
    }
    out = {}
    for name, pat in pats.items():
        m = re.search(pat, content, re.S)
        out[name] = _norm(m.group(0)) if m else None
    return out


def _room_prices_from_rooms_page(rooms):
    """房號 → (房名, 平日起價, 旺季起價或 None)。價格標「平日 NT$… 起」（Ricky 2026-11-07 定的標準）。"""
    prices = {}
    visible_rooms = _strip_html_comments(rooms)
    for m in re.finditer(r'<article class="room-showcase[^"]*" id="room-(\d+)">(.*?)</article>', visible_rooms, re.S):
        name = re.search(r'<h2 class="room-name">(.*?)</h2>', m.group(2), re.S)
        text = re.sub(r'<[^>]+>', '', m.group(2))
        price = re.search(r'平日 NT\$([\d,]+) 起', text)
        peak = re.search(r'旺季 NT\$([\d,]+) 起', text)
        if name and price:
            prices[m.group(1)] = (re.sub(r'<[^>]+>', '', name.group(1)).strip(), price.group(1),
                                  peak.group(1) if peak else None)
    return prices


def verify_sitewide(workspace_dir):
    errors = []
    public = os.path.join(workspace_dir, 'public')
    pages = {os.path.splitext(os.path.basename(p))[0]: read(p) for p in glob.glob(os.path.join(public, '*.html'))}

    # 6. 共用區塊與共用樣式一致（以 index.html 為準）
    common_css_path = os.path.join(public, 'assets', 'common.css')
    subpage_css_path = os.path.join(public, 'assets', 'subpage.css')
    if not os.path.isfile(common_css_path):
        errors.append('缺少全站共用樣式檔 public/assets/common.css')
    else:
        cc = read(common_css_path)
        if not re.search(r'\.fullscreen-menu\.open\s*\{[^}]*opacity\s*:\s*1', cc, re.S):
            errors.append('common.css 缺少 .fullscreen-menu.open 顯示規則（全螢幕選單會打不開）')
        if 'html.menu-open' not in cc:
            errors.append('common.css 缺少 html.menu-open 鎖捲動樣式')
        if 'body.menu-open nav' not in cc:
            errors.append('common.css 缺少 body.menu-open nav 反白樣式')
        if '.no-js .reveal-up' not in cc:
            errors.append('common.css 缺少 .no-js .reveal-up 防隱形保底樣式')

    if not os.path.isfile(subpage_css_path):
        errors.append('缺少內頁共用樣式檔 public/assets/subpage.css')

    if all(p in pages for p in SHARED_PAGES):
        base = _shared_blocks(pages['index'])
        subpage_css_text = read(subpage_css_path) if os.path.isfile(subpage_css_path) else ""
        for name, block in base.items():
            if block is None:
                errors.append(f'index.html 找不到共用區塊「{name}」')
        for page in SHARED_PAGES:
            c = pages[page]
            if not re.search(r'<link\s+rel="stylesheet"\s+href="/assets/common\.css(?:\?[^"]*)?">', c):
                errors.append(f'{page}.html 未引入 /assets/common.css')
            if page in SUBPAGE_CSS_PAGES and not re.search(r'<link\s+rel="stylesheet"\s+href="/assets/subpage\.css(?:\?[^"]*)?">', c):
                errors.append(f'{page}.html 未引入 /assets/subpage.css')
            # 確保每一頁皆有明確 body 背景色定義，且內嵌 <style> 無括號失衡或殘缺選擇器吃掉 @media
            inline_styles = re.findall(r'<style>(.*?)</style>', c, re.S)
            inline_css = '\n'.join(inline_styles)
            stripped_css = re.sub(r'/\*.*?\*/', '', inline_css, flags=re.S)
            if stripped_css.count('{') != stripped_css.count('}'):
                errors.append(f'{page}.html 內嵌 <style> 大括號數量不平衡')
            for m_orph in re.finditer(r'(?:^|[};])\s*([^{};]+?)\s*\{', stripped_css):
                sel_txt = re.sub(r'\s+', ' ', m_orph.group(1)).strip()
                if ('@media' in sel_txt and not sel_txt.startswith('@media')) or ('@keyframes' in sel_txt and not sel_txt.startswith('@keyframes')):
                    errors.append(f'{page}.html 內嵌 CSS 偵測到殘缺選擇器吃掉區塊：「{sel_txt[:60]}」')
            eff_css = stripped_css + ('\n' + subpage_css_text if page in SUBPAGE_CSS_PAGES else '')
            if not re.search(r'(?:^|[}\s])body\s*\{[^}]*background(?:-color)?\s*:', eff_css, re.S):
                errors.append(f'{page}.html 缺少 body 背景色定義（頁面底色會退回純白）')
            if '澎湖縣第734號民宿' not in c or '0933-636-373' not in c:
                errors.append(f'{page}.html 頁尾缺少正確民宿登記證（澎湖縣第734號民宿）或電話（0933-636-373）')
            if page != 'index':
                blocks = _shared_blocks(c)
                for name, block in blocks.items():
                    if base[name] is not None and block != base[name]:
                        errors.append(f'{page}.html 的「{name}」與 index.html 不一致（請執行 python tools/sync_shared_blocks.py）')

    # 7. 每個網頁路徑在 _headers 都要有 Cache-Control（Cloudflare 會把多條規則的同名標頭串起來，所以不放在 /*）
    headers_path = os.path.join(public, '_headers')
    if os.path.isfile(headers_path):
        rules, cur = {}, None
        for line in read(headers_path).splitlines():
            if not line.strip() or line.lstrip().startswith('#'):
                continue
            if not line[0].isspace():
                cur = line.strip()
                rules.setdefault(cur, [])
            elif cur:
                rules[cur].append(line.strip().lower())
        for page in sorted(pages):
            if page == '404':
                continue
            route = '/' if page == 'index' else '/' + page
            if not any(h.startswith('cache-control:') for h in rules.get(route, [])):
                errors.append(f'_headers 沒有 {route} 的 Cache-Control（新增頁面要補一條）')

    # 8. 站內連結：/開頭的連結要對得到檔案、頁面或 _redirects；#錨點要有對應的 id
    redirects = set()
    redirects_path = os.path.join(public, '_redirects')
    if os.path.isfile(redirects_path):
        for line in read(redirects_path).splitlines():
            if line.strip() and not line.lstrip().startswith('#'):
                redirects.add(line.split()[0])

    def page_of(path):
        if path in ('', '/'):
            return 'index'
        name = path.strip('/')
        if name.endswith('.html'):
            name = name[:-5]
        return name if name in pages else None

    pages_visible = {k: _strip_html_comments(v) for k, v in pages.items()}

    for page, content in sorted(pages_visible.items()):
        bad = []
        for href in re.findall(r'<a\b[^>]*?\shref="([^"]+)"', content):
            href = href.replace('&amp;', '&')
            if href.startswith('#'):
                frag, target = href[1:], page
            elif href.startswith('/') and not href.startswith('//'):
                path, _, frag = href.partition('#')
                path = unquote(path.split('?')[0])
                target = page_of(path)
                if target is None:
                    if path in redirects or os.path.isfile(os.path.join(public, path.lstrip('/'))):
                        continue
                    bad.append(f'{href}（找不到頁面或檔案）')
                    continue
            else:
                continue
            if frag and not re.search(r'\sid="%s"' % re.escape(frag), pages_visible[target]):
                bad.append(f'{href}（{target}.html 沒有 id="{frag}"）')
        for b in sorted(set(bad)):
            errors.append(f'{page}.html 的站內連結 {b}')

    # 9. sitemap.xml 的 lastmod 不能早於該頁最後一次 commit
    sitemap_path = os.path.join(public, 'sitemap.xml')
    try:
        shallow = subprocess.run(['git', 'rev-parse', '--is-shallow-repository'], cwd=workspace_dir,
                                 capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        shallow = None
    if os.path.isfile(sitemap_path):
        if shallow is None or shallow.returncode != 0:
            print('ℹ️  不是 git 工作目錄，略過 sitemap 日期檢查')
        elif shallow.stdout.strip() == 'true':
            print('ℹ️  淺層 clone 沒有完整歷史，略過 sitemap 日期檢查')
        else:
            for loc, lastmod in re.findall(r'<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>', read(sitemap_path)):
                route = re.sub(r'^https?://[^/]+', '', loc) or '/'
                page = page_of(route)
                if page is None:
                    errors.append(f'sitemap.xml 的 {loc} 對不到任何頁面')
                    continue
                last = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', f'public/{page}.html'], cwd=workspace_dir,
                                      capture_output=True, text=True, timeout=30).stdout.strip()
                if last and last > lastmod[:10]:
                    errors.append(f'sitemap.xml 的 {loc} lastmod 是 {lastmod}，但這頁 {last} 有改過（改頁面時一起更新日期）')

    # 10. 房型價格：房型頁 ↔ 房型一覽、首頁房型卡、llms.txt
    if 'rooms' in pages_visible:
        prices = _room_prices_from_rooms_page(pages_visible['rooms'])
        if len(prices) < 5:
            errors.append('房型頁找不到 5 種房型的「平日 NT$… 起」價格')
        for room, price in re.findall(r'<a href="#room-(\d+)">.*?</a></th>(?:<td>[^<]*</td>){2}<td>NT\$([\d,]+)</td>', pages_visible['rooms']):
            if room in prices and prices[room][1] != price:
                errors.append(f'房型一覽的 {room} 寫 NT${price}，房型卡寫 NT${prices[room][1]}')
        for room, card in re.findall(r'<a class="home-room[^"]*" href="/rooms#room-(\d+)">(.*?)</a>', pages_visible.get('index', ''), re.S):
            if room not in prices:
                continue
            card = re.sub(r'<[^>]+>', '', card)
            price = re.search(r'平日 NT\$([\d,]+) 起', card)
            peak = re.search(r'旺季 NT\$([\d,]+) 起', card)
            if not price:
                errors.append(f'首頁房型卡 {room} 找不到「平日 NT$… 起」')
            elif price.group(1) != prices[room][1]:
                errors.append(f'首頁房型卡 {room} 寫 NT${price.group(1)}，房型頁寫 NT${prices[room][1]}')
            if peak and peak.group(1) != prices[room][2]:
                errors.append(f'首頁房型卡 {room} 旺季寫 NT${peak.group(1)}，房型頁寫 {prices[room][2] and "NT$" + prices[room][2]}')
        llms_path = os.path.join(public, 'llms.txt')
        if os.path.isfile(llms_path):
            llms = read(llms_path)
            for room, (name, price, peak) in prices.items():
                line = next((ln for ln in llms.splitlines() if ln.startswith('- ' + name)), None)
                if line is None:
                    errors.append(f'llms.txt 找不到「{name}」這一行')
                    continue
                if f'平日 NT${price} 起' not in line:
                    errors.append(f'llms.txt 的「{name}」平日價格與房型頁（NT${price}）不同')
                llms_peak = re.search(r'旺季 NT\$([\d,]+) 起', line)
                if (llms_peak.group(1) if llms_peak else None) != peak:
                    errors.append(f'llms.txt 的「{name}」旺季價格與房型頁不同（房型頁：{peak and "NT$" + peak or "沒寫"}）')

    # 11. FAQ 正文 ↔ FAQPage JSON-LD 一致性檢核
    for page, content in sorted(pages.items()):
        vis_qs = [
            _norm(re.sub(r'<[^>]+>', '', m))
            for m in re.findall(r'<button[^>]*class="[^"]*faq-question[^"]*"[^>]*>(.*?)</button>', content, re.S)
        ]
        faq_json = None
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', content, re.S):
            try:
                data = json.loads(block)
            except json.JSONDecodeError:
                continue
            if isinstance(data, dict) and data.get('@type') == 'FAQPage':
                faq_json = data
                break
        if vis_qs or faq_json:
            json_qs = [
                _norm(item.get('name', ''))
                for item in (faq_json.get('mainEntity', []) if faq_json else [])
                if isinstance(item, dict)
            ]
            if len(vis_qs) != len(json_qs):
                errors.append(f'{page}.html 的 FAQ 題數不同步：頁面顯示 {len(vis_qs)} 題，FAQPage JSON-LD 有 {len(json_qs)} 題')
            elif page != 'moses':
                # moses.html 既有 JSON-LD 標題為精簡版；其餘頁面要求逐題標題一致
                for idx, (vq, jq) in enumerate(zip(vis_qs, json_qs), start=1):
                    if vq != jq:
                        errors.append(f'{page}.html 第 {idx} 題 FAQ 標題與 JSON-LD 不一致（頁面：「{vq}」 vs JSON-LD：「{jq}」）')

    # 12. 全站核心事實與禁用錯字稽核（涵蓋所有 HTML 與 llms.txt）
    audit_targets = [(f'{p}.html', c) for p, c in sorted(pages.items())]
    llms_path = os.path.join(public, 'llms.txt')
    if os.path.isfile(llms_path):
        audit_targets.append(('llms.txt', read(llms_path)))
    for fname, txt in audit_targets:
        for pat, reason in BANNED_PATTERNS:
            m = re.search(pat, txt)
            if m:
                errors.append(f'{fname} 偵測到禁用／過時內容「{m.group(0)}」：{reason}')

    return errors


if __name__ == "__main__":
    success = verify_site()
    sys.exit(0 if success else 1)
