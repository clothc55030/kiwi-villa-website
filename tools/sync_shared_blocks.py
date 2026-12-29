#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
澎湖期遇度假會館 (Kiwi Villa) - 全站共用區塊單一來源同步工具
同步 14 個主要內容頁：
1. 共用外部樣式連結 (/assets/common.css?v=...)
2. 頂部導覽列 (.nav-actions)：房型設施、包棟方案、澎湖攻略▾下拉、線上訂房、Menu
3. 全螢幕選單 (.fullscreen-menu)：桌機左右兩欄分區（會館與住宿 / 澎湖攻略）＋底部行動按鈕
4. noscript 導覽、頁尾、手機浮動列、GA4 點擊追蹤與當前頁高亮腳本
（不包含住客專屬工具頁 wantai.html 與錯誤頁 404.html）
"""

import os
import re
import sys

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

CONTENT_PAGES = [
    "index", "intro", "rooms", "private-villa", "location", "reviews",
    "guides", "moses", "fireworks", "car-rental", "souvenirs", "experiences", "faq", "policy",
]

COMMON_CSS_VERSION = "20261229"
COMMON_CSS_LINK = f'    <link rel="stylesheet" href="/assets/common.css?v={COMMON_CSS_VERSION}">'

NAV_ACTIONS = """<!-- NAV_ACTIONS:BEGIN --><div class="nav-actions">
            <a href="/rooms" class="nav-direct-link">房型設施</a>
            <a href="/private-villa" class="nav-direct-link">包棟方案</a>
            <div class="nav-dropdown">
                <button type="button" class="nav-direct-link nav-dropdown-trigger" aria-haspopup="true" aria-expanded="false">澎湖攻略 <span class="nav-caret" aria-hidden="true">▾</span></button>
                <div class="nav-dropdown-panel" role="menu" aria-label="澎湖旅遊攻略">
                    <a href="/guides" role="menuitem">攻略總覽<small>所有行程與工具</small></a>
                    <a href="/moses" role="menuitem">摩西分海查詢<small>潮汐時刻與日出場</small></a>
                    <a href="/fireworks" role="menuitem">花火節攻略<small>觀賞點與避塞車</small></a>
                    <a href="/car-rental" role="menuitem">租車價目預約<small>汽機車價目與免費接駁</small></a>
                    <a href="/souvenirs" role="menuitem">伴手禮攻略<small>挑選與機場托運</small></a>
                    <a href="/experiences" role="menuitem">澎湖玩法體驗<small>跳島、水上與親子精選</small></a>
                </div>
            </div>
            <a href="https://booking.owlting.com/kiwi-villa?adult=2" target="_blank" rel="noopener noreferrer" class="nav-book-btn">線上訂房</a>
            <button class="menu-btn" id="menu-toggle" aria-label="Menu 選單" aria-expanded="false" aria-controls="fullscreen-menu">Menu</button>
        </div><!-- NAV_ACTIONS:END -->"""

NOSCRIPT_NAV = """    <noscript>
        <nav style="background:#162431;padding:1rem 2rem;text-align:center;">
            <a href="/" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">首頁</a>
            <a href="/intro" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">會館介紹</a>
            <a href="/rooms" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">房型設施</a>
            <a href="/private-villa" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">包棟方案</a>
            <a href="/location" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">地理資訊</a>
            <a href="/reviews" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">客戶評價</a>
            <a href="/guides" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">澎湖攻略</a>
            <a href="/moses" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">摩西分海</a>
            <a href="/fireworks" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">花火節攻略</a>
            <a href="/car-rental" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">租車價目預約</a>
            <a href="/souvenirs" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">伴手禮攻略</a>
            <a href="/experiences" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">澎湖玩法體驗</a>
            <a href="/faq" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">常見問題</a>
            <a href="/policy" style="color:#F9F7F3;margin:0 1rem;text-decoration:none;">訂房須知</a>
        </nav>
    </noscript>"""

FULLSCREEN_MENU = """    <!-- FULLSCREEN_MENU:BEGIN -->
    <div class="fullscreen-menu" id="fullscreen-menu">
        <div class="menu-inner">
            <div class="menu-col">
                <p class="menu-col-label">The Villa · 會館與住宿</p>
                <div class="menu-links">
                    <a href="/" class="menu-link">首頁 Home</a>
                    <a href="/intro" class="menu-link">細說期遇 The Villa</a>
                    <a href="/rooms" class="menu-link">房型設施 Rooms</a>
                    <a href="/private-villa" class="menu-link">包棟方案 Private Villa</a>
                    <a href="/location" class="menu-link">地理資訊 Location</a>
                    <a href="/reviews" class="menu-link">客戶評價 Reviews</a>
                    <a href="/faq" class="menu-link">常見問題 FAQ</a>
                    <a href="/policy" class="menu-link">訂房須知 Policy</a>
                </div>
            </div>
            <div class="menu-col">
                <p class="menu-col-label">Penghu Guides · 澎湖攻略</p>
                <div class="menu-links">
                    <a href="/guides" class="menu-link">攻略總覽 All Guides</a>
                    <a href="/moses" class="menu-link">摩西分海查詢 Moses Tide</a>
                    <a href="/fireworks" class="menu-link">花火節攻略 Fireworks</a>
                    <a href="/car-rental" class="menu-link">租車價目預約 Car Rental</a>
                    <a href="/souvenirs" class="menu-link">伴手禮攻略 Souvenirs</a>
                    <a href="/experiences" class="menu-link">澎湖玩法體驗 Experiences</a>
                </div>
            </div>
            <div class="menu-cta-wrap">
                <a href="https://booking.owlting.com/kiwi-villa?adult=2" class="menu-link menu-cta-primary"
                    target="_blank" rel="noopener noreferrer">立即訂房 Book Now</a>
                <a href="https://page.line.me/ucz4004x" class="menu-link menu-cta-secondary"
                    target="_blank" rel="noopener noreferrer">LINE 諮詢與包棟</a>
            </div>
        </div>
    </div>
    <!-- FULLSCREEN_MENU:END -->"""

FOOTER = """    <footer>
        <div class="footer-grid">
            <div class="footer-info">
                <div class="footer-logo">KIWI VILLA</div>
                <p>澎湖馬公市區精品住宿<br>全館附陽台與豪華電梯</p>
                <p class="footer-license">民宿登記證　澎湖縣第734號民宿</p>
            </div>
            <div class="footer-links footer-pages" role="navigation" aria-label="網站導覽">
                <h2>Explore</h2>
                <a href="/">首頁</a>
                <a href="/intro">細說期遇</a>
                <a href="/rooms">房型設施</a>
                <a href="/private-villa">包棟方案</a>
                <a href="/location">地理資訊</a>
                <a href="/reviews">客戶評價</a>
                <a href="/faq">常見問題</a>
                <a href="/policy">訂房須知</a>
            </div>
            <div class="footer-links footer-guides" role="navigation" aria-label="澎湖攻略導覽">
                <h2>Guides</h2>
                <a href="/guides">攻略總覽</a>
                <a href="/moses">摩西分海</a>
                <a href="/fireworks">花火節攻略</a>
                <a href="/car-rental">租車價目預約</a>
                <a href="/souvenirs">伴手禮攻略</a>
                <a href="/experiences">澎湖玩法體驗</a>
            </div>
            <div class="footer-links footer-connect">
                <h2>Social</h2>
                <a href="https://www.instagram.com/kiwi_villa/" target="_blank" rel="noopener noreferrer">Instagram</a>
                <a href="https://www.facebook.com/kiwivilla.home/" target="_blank" rel="noopener noreferrer">Facebook</a>
                <a href="https://page.line.me/ucz4004x" target="_blank" rel="noopener noreferrer">LINE 官方帳號</a>
                <h2 class="footer-subhead">Contact</h2>
                <a href="https://www.google.com/maps/place/?q=place_id:ChIJp82ruCFbbDQRm-ZmRMmpVyE" target="_blank" rel="noopener noreferrer">澎湖縣馬公市西衛里347號</a>
                <a href="tel:0933636373">0933-636-373</a>
            </div>
        </div>
        <div class="footer-bottom">
            <p>&copy; 2027 Kiwi Villa. All Rights Reserved.</p>
            <p>Designed by Ricky Wang</p>
        </div>
    </footer>"""

MOBILE_CTA_BAR = """    <!-- 手機浮動 CTA：訂房 + LINE（僅 ≤768px 顯示） -->
    <div class="mobile-cta-bar" role="navigation" aria-label="快速訂房">
        <a href="https://booking.owlting.com/kiwi-villa?adult=2" class="mobile-cta-book" target="_blank" rel="noopener noreferrer"><svg class="icon" width="0.875em" height="1em" viewBox="0 0 448 512" aria-hidden="true" focusable="false"><path d="M128 0c17.7 0 32 14.3 32 32V64H288V32c0-17.7 14.3-32 32-32s32 14.3 32 32V64h48c26.5 0 48 21.5 48 48v48H0V112C0 85.5 21.5 64 48 64H96V32c0-17.7 14.3-32 32-32zM0 192H448V464c0 26.5-21.5 48-48 48H48c-26.5 0-48-21.5-48-48V192zM329 305c9.4-9.4 9.4-24.6 0-33.9s-24.6-9.4-33.9 0l-95 95-47-47c-9.4-9.4-24.6-9.4-33.9 0s-9.4 24.6 0 33.9l64 64c9.4 9.4 24.6 9.4 33.9 0L329 305z"/></svg> 線上訂房</a>
        <a href="https://page.line.me/ucz4004x" class="mobile-cta-line" target="_blank" rel="noopener noreferrer"><svg class="icon" width="1em" height="1em" viewBox="0 0 512 512" aria-hidden="true" focusable="false"><path d="M311 196.8v81.3c0 2.1-1.6 3.7-3.7 3.7h-13c-1.3 0-2.4-.7-3-1.5l-37.3-50.3v48.2c0 2.1-1.6 3.7-3.7 3.7h-13c-2.1 0-3.7-1.6-3.7-3.7V196.9c0-2.1 1.6-3.7 3.7-3.7h12.9c1.1 0 2.4 .6 3 1.6l37.3 50.3V196.9c0-2.1 1.6-3.7 3.7-3.7h13c2.1-.1 3.8 1.6 3.8 3.5zm-93.7-3.7h-13c-2.1 0-3.7 1.6-3.7 3.7v81.3c0 2.1 1.6 3.7 3.7 3.7h13c2.1 0 3.7-1.6 3.7-3.7V196.8c-1.9-1.6-3.7-3.7-3.7-3.7zm-31.4 68.1H150.3V196.8c0-2.1-1.6-3.7-3.7-3.7h-13c-2.1 0-3.7 1.6-3.7 3.7v81.3c0 1 .3 1.8 1 2.5c.7 .6 1.5 1 2.5 1h52.2c2.1 0 3.7-1.6 3.7-3.7v-13c0-1.9-1.6-3.7-3.5-3.7zm193.7-68.1H327.3c-1.9 0-3.7 1.6-3.7 3.7v81.3c0 1.9 1.6 3.7 3.7 3.7h52.2c2.1 0 3.7-1.6 3.7-3.7V265c0-2.1-1.6-3.7-3.7-3.7H344V247.7h35.5c2.1 0 3.7-1.6 3.7-3.7V230.9c0-2.1-1.6-3.7-3.7-3.7H344V213.5h35.5c2.1 0 3.7-1.6 3.7-3.7v-13c-.1-1.9-1.7-3.7-3.7-3.7zM512 93.4V419.4c-.1 51.2-42.1 92.7-93.4 92.6H92.6C41.4 511.9-.1 469.8 0 418.6V92.6C.1 41.4 42.2-.1 93.4 0H419.4c51.2 .1 92.7 42.1 92.6 93.4zM441.6 233.5c0-83.4-83.7-151.3-186.4-151.3s-186.4 67.9-186.4 151.3c0 74.7 66.3 137.4 155.9 149.3c21.8 4.7 19.3 12.7 14.4 42.1c-.8 4.7-3.8 18.4 16.1 10.1s107.3-63.2 146.5-108.2c27-29.7 39.9-59.8 39.9-93.1z"/></svg> LINE 直訂優惠</a>
    </div>"""

GA4_TRACKING = """    <script>
        // 轉換追蹤（GA4 事件）＋ 導覽列／選單當前頁面高亮與下拉互動
        (function () {
            var initNav = function () {
                var cur = (location.pathname || '/').replace(/\\.html$/, '').replace(/\\/+$/, '') || '/';
                document.querySelectorAll('.nav-actions a[href], .fullscreen-menu a[href]').forEach(function (a) {
                    var h = (a.getAttribute('href') || '').split('#')[0].split('?')[0];
                    if (!h.startsWith('/')) return;
                    var norm = h.replace(/\\.html$/, '').replace(/\\/+$/, '') || '/';
                    if (norm === cur) a.setAttribute('aria-current', 'page');
                });
                var dd = document.querySelector('.nav-dropdown');
                var trg = dd && dd.querySelector('.nav-dropdown-trigger');
                if (trg && ['/guides', '/moses', '/fireworks', '/car-rental', '/souvenirs', '/experiences'].indexOf(cur) !== -1) {
                    trg.setAttribute('data-active', 'true');
                }
                // 點擊「澎湖攻略」按鈕只切換下拉選單，不跳轉頁面
                if (dd && trg) {
                    var closeDd = function () {
                        dd.classList.remove('is-open');
                        trg.setAttribute('aria-expanded', 'false');
                    };
                    trg.addEventListener('click', function (e) {
                        e.stopPropagation();
                        var open = dd.classList.toggle('is-open');
                        trg.setAttribute('aria-expanded', open ? 'true' : 'false');
                        if (!open) trg.blur();
                    });
                    document.addEventListener('click', function (e) {
                        if (!dd.contains(e.target)) closeDd();
                    });
                    document.addEventListener('keydown', function (e) {
                        if (e.key === 'Escape' && dd.classList.contains('is-open')) {
                            closeDd();
                            trg.focus();
                        }
                    });
                }
            };
            if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', initNav);
            } else {
                initNav();
            }
        })();

        document.addEventListener('click', function (e) {
            var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
            if (!a || typeof gtag !== 'function') return;
            var href = a.getAttribute('href') || '';
            var name = /owlting\\.com|owlnest/i.test(href) ? 'booking_click'
                : /line\\.me/i.test(href) ? 'line_click'
                : /^tel:/i.test(href) ? 'phone_click'
                : /klook\\.com/i.test(href) ? 'affiliate_click' : '';
            if (!name) return;
            var sec = a.closest('section');
            var where = a.closest('.mobile-cta-bar') ? 'mobile_bar'
                : a.closest('.fullscreen-menu') ? 'menu'
                : a.closest('nav') ? 'nav'
                : a.closest('footer') ? 'footer'
                : a.closest('.avail') ? 'avail'
                : a.closest('.room-showcase') ? 'room_card'
                : a.closest('#whole-villa') ? 'whole_villa'
                : sec ? (sec.id || (sec.className || '').split(' ')[0] || 'section')
                : 'page';
            var params = { link_location: where, link_text: (a.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 40) };
            var card = a.closest('.room-showcase');
            if (card && card.id) params.room = card.id.replace('room-', '');
            if (name === 'affiliate_click') {
                params.partner = 'klook';
                if (a.dataset && a.dataset.klook) params.item_key = a.dataset.klook;
            }
            if (name === 'booking_click') {
                (href.split('?')[1] || '').split('#')[0].split('&').forEach(function (kv) {
                    var p = kv.split('=');
                    if (p[0] === 'start') params.checkin = p[1];
                    else if (p[0] === 'end') params.checkout = p[1];
                    else if (p[0] === 'adult' && Number(p[1])) params.adult = Number(p[1]);
                });
            }
            gtag('event', name, params);
        }, true);
    </script>"""


def replace_once(content, pat, repl, label, slug):
    new_content, count = re.subn(pat, lambda _m: repl, content, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError(f"{slug}.html 無法匹配「{label}」(count={count})")
    return new_content


def sync_all():
    workspace = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    public_dir = os.path.join(workspace, "public")

    for slug in CONTENT_PAGES:
        path = os.path.join(public_dir, f"{slug}.html")
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        # 1. 確保引入最新版共用外部樣式 /assets/common.css，並清除舊版內聯 NAV-UPGRADE 區塊
        content = re.sub(r"\s*/\* NAV-UPGRADE:BEGIN \*/.*?/\* NAV-UPGRADE:END \*/\s*", "\n", content, flags=re.S)
        if re.search(r'<link\s+rel="stylesheet"\s+href="/assets/common\.css[^"]*">', content):
            content = replace_once(
                content,
                r'    ?<link\s+rel="stylesheet"\s+href="/assets/common\.css[^"]*">',
                COMMON_CSS_LINK,
                "common.css 連結",
                slug,
            )
        else:
            content = replace_once(
                content,
                r"<style>",
                f"{COMMON_CSS_LINK}\n    <style>",
                "插入 common.css 連結",
                slug,
            )

        # 2. 更新 .nav-actions
        if "<!-- NAV_ACTIONS:BEGIN -->" in content:
            content = replace_once(
                content,
                r"<!-- NAV_ACTIONS:BEGIN -->.*?<!-- NAV_ACTIONS:END -->",
                NAV_ACTIONS,
                "NAV_ACTIONS 標記區塊",
                slug,
            )
        else:
            content = replace_once(
                content,
                r'<div class="nav-actions">.*?</div>',
                NAV_ACTIONS,
                "原始 nav-actions",
                slug,
            )

        # 3. 更新 noscript 導覽
        content = replace_once(
            content,
            r"    ?<noscript>\s*<nav[^>]*>.*?</nav>\s*</noscript>",
            NOSCRIPT_NAV,
            "noscript 導覽",
            slug,
        )

        # 4. 更新兩欄全螢幕選單
        if "<!-- FULLSCREEN_MENU:BEGIN -->" in content:
            content = replace_once(
                content,
                r"    ?<!-- FULLSCREEN_MENU:BEGIN -->.*?<!-- FULLSCREEN_MENU:END -->",
                FULLSCREEN_MENU,
                "FULLSCREEN_MENU 標記區塊",
                slug,
            )
        else:
            content = replace_once(
                content,
                r'    ?<div class="fullscreen-menu".*?</div>\s*</div>',
                FULLSCREEN_MENU,
                "原始全螢幕選單",
                slug,
            )

        # 5. 移除殘留的橫向快速切換列（若有）
        content = re.sub(r"\s*<!-- GUIDE_SUBNAV:BEGIN -->.*?<!-- GUIDE_SUBNAV:END -->", "", content, flags=re.S)
        # 6. 更新頁尾、手機浮動列與 GA4 追蹤腳本
        content = replace_once(content, r"    ?<footer>.*?</footer>", FOOTER, "頁尾", slug)
        content = replace_once(
            content,
            r"(?:    ?<!-- 手機浮動 CTA[^>]*-->\s*)?    ?<div class=\"mobile-cta-bar\".*?</div>",
            MOBILE_CTA_BAR,
            "手機浮動列",
            slug,
        )
        content = replace_once(
            content,
            r"    ?<script>\s*// 轉換追蹤（GA4 事件）.*?</script>",
            GA4_TRACKING,
            "GA4 點擊追蹤",
            slug,
        )

        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print(f"✅ 已同步 [{slug}.html]")


if __name__ == "__main__":
    sync_all()
