#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
澎湖期遇度假會館 (Kiwi Villa) - 全站共用區塊單一來源同步工具
同步 13 個主要內容頁：
1. 頂部導覽列 (.nav-actions)：房型設施、包棟方案、澎湖攻略▾下拉、線上訂房、Menu
2. 全螢幕選單 (.fullscreen-menu)：桌機左右兩欄分區（會館與住宿 / 澎湖攻略）＋底部行動按鈕
3. noscript 導覽、頁尾、手機浮動列、GA4 點擊追蹤與當前頁高亮腳本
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
    "guides", "moses", "fireworks", "souvenirs", "experiences", "faq", "policy",
]

NAV_ACTIONS = """<!-- NAV_ACTIONS:BEGIN --><div class="nav-actions">
            <a href="/rooms" class="nav-direct-link">房型設施</a>
            <a href="/private-villa" class="nav-direct-link">包棟方案</a>
            <div class="nav-dropdown">
                <button type="button" class="nav-direct-link nav-dropdown-trigger" aria-haspopup="true" aria-expanded="false">澎湖攻略 <span class="nav-caret" aria-hidden="true">▾</span></button>
                <div class="nav-dropdown-panel" role="menu" aria-label="澎湖旅遊攻略">
                    <a href="/guides" role="menuitem">攻略總覽<small>所有行程與工具</small></a>
                    <a href="/moses" role="menuitem">摩西分海查詢<small>潮汐時刻與日出場</small></a>
                    <a href="/fireworks" role="menuitem">花火節攻略<small>觀賞點與避塞車</small></a>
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

NAV_UPGRADE_CSS = """        /* NAV-UPGRADE:BEGIN */
        /* 1. 頂部導覽列下拉選單（澎湖攻略 ▾） */
        .nav-actions { gap: 1.25rem; }
        .nav-direct-link[aria-current="page"],
        .nav-dropdown-trigger[data-active="true"] {
            color: var(--color-accent);
            opacity: 1;
            text-decoration: underline;
            text-underline-offset: 6px;
        }
        .nav-dropdown { position: relative; display: inline-flex; align-items: center; }
        button.nav-dropdown-trigger {
            background: none;
            border: none;
            padding: 0;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
        }
        .nav-caret { font-size: 0.72em; transition: transform 0.25s ease; }
        .nav-dropdown:hover .nav-caret,
        .nav-dropdown.is-open .nav-caret { transform: rotate(180deg); }
        .nav-dropdown-panel {
            position: absolute;
            top: calc(100% + 0.45rem);
            right: -0.6rem;
            min-width: 224px;
            background: #F9F7F3;
            color: #162431;
            border: 1px solid rgba(142, 112, 75, 0.28);
            border-radius: 4px;
            box-shadow: 0 12px 32px rgba(22, 36, 49, 0.14);
            padding: 0.45rem;
            display: flex;
            flex-direction: column;
            gap: 0.1rem;
            opacity: 0;
            visibility: hidden;
            transform: translateY(6px);
            transition: opacity 0.22s ease, transform 0.22s ease, visibility 0.22s ease;
            z-index: 150;
        }
        /* 防滑出間隙：面板上方保留透明橋接區 */
        .nav-dropdown-panel::before {
            content: '';
            position: absolute;
            top: -0.6rem;
            left: 0;
            right: 0;
            height: 0.6rem;
        }
        .nav-dropdown:hover .nav-dropdown-panel,
        .nav-dropdown.is-open .nav-dropdown-panel {
            opacity: 1;
            visibility: visible;
            transform: translateY(0);
        }
        .nav-dropdown-panel a {
            display: flex;
            flex-direction: column;
            padding: 0.55rem 0.85rem;
            text-decoration: none;
            color: #162431;
            font-family: var(--font-body);
            font-size: 0.9rem;
            letter-spacing: 0.06em;
            border-radius: 3px;
            transition: background 0.18s ease, color 0.18s ease;
            white-space: nowrap;
        }
        .nav-dropdown-panel a small {
            font-size: 0.75rem;
            color: #5A6B7C;
            letter-spacing: 0.04em;
            margin-top: 0.1rem;
        }
        .nav-dropdown-panel a:hover,
        .nav-dropdown-panel a:focus-visible,
        .nav-dropdown-panel a[aria-current="page"] {
            background: #EFECE4;
            color: #806340;
        }
        @media (max-width: 992px) {
            .nav-direct-link,
            .nav-dropdown,
            .nav-book-btn {
                display: none !important;
            }
        }
        body.menu-open .nav-dropdown { display: none !important; }

        /* 2. 全螢幕選單：基礎開關動畫＋左右兩欄分區（會館與住宿 / 澎湖攻略） */
        .fullscreen-menu {
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            height: 100dvh;
            background: var(--color-ocean);
            z-index: 90;
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
            align-items: center;
            overflow-y: auto;
            overscroll-behavior: contain;
            box-sizing: border-box;
            --menu-top: 88px;
            --menu-fit: calc(100vh - var(--menu-top) - 142px);
            padding: var(--menu-top) 6% 2rem;
            visibility: hidden;
            opacity: 0;
            transition: opacity 0.45s cubic-bezier(0.4, 0, 0.2, 1),
                        visibility 0.45s cubic-bezier(0.4, 0, 0.2, 1);
            will-change: opacity;
        }
        @supports (height: 100dvh) {
            .fullscreen-menu {
                --menu-fit: calc(100dvh - var(--menu-top) - 142px);
            }
        }
        .fullscreen-menu.open {
            visibility: visible;
            opacity: 1;
        }
        html.menu-open {
            overflow: hidden;
            scrollbar-gutter: stable;
        }
        body.menu-open nav {
            mix-blend-mode: normal !important;
            color: var(--color-bg) !important;
            background: transparent !important;
            box-shadow: none !important;
        }
        body.menu-open .logo-img {
            filter: brightness(0) invert(1) !important;
        }
        body.menu-open .noise-overlay {
            display: none;
        }
        .menu-inner {
            width: 100%;
            max-width: 960px;
            margin: auto 0;
            display: grid;
            grid-template-columns: 1fr 1fr;
            column-gap: clamp(2rem, 6vw, 5rem);
            row-gap: 1.5rem;
            align-items: start;
        }
        .menu-col {
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        .menu-col-label {
            font-family: var(--font-body);
            font-size: 0.78rem;
            letter-spacing: 0.22em;
            text-transform: uppercase;
            color: var(--color-accent);
            margin-bottom: 0.85rem;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid rgba(249, 247, 243, 0.16);
            width: min(290px, 100%);
            text-align: center;
        }
        .fullscreen-menu .menu-links {
            display: flex;
            flex-direction: column;
            gap: clamp(0.15rem, calc(var(--menu-fit) * 0.012), 0.65rem);
            margin: 0;
            text-align: center;
        }
        .fullscreen-menu .menu-link {
            font-family: var(--font-display);
            font-style: italic;
            color: var(--color-bg);
            text-decoration: none;
            font-size: clamp(1.1rem, calc(var(--menu-fit) * 0.044), 1.85rem);
            padding: 0.35rem 1rem;
            min-height: 44px;
            box-sizing: border-box;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            opacity: 0;
            transform: translateY(20px);
            transition: opacity 0.5s cubic-bezier(0.16, 1, 0.3, 1),
                        transform 0.5s cubic-bezier(0.16, 1, 0.3, 1),
                        color 0.15s ease;
        }
        .fullscreen-menu.open .menu-link {
            opacity: 1;
            transform: translateY(0);
        }
        .fullscreen-menu .menu-link:hover {
            color: var(--color-accent);
            transition-delay: 0s, 0s, 0s;
        }
        .fullscreen-menu:not(.open) .menu-link {
            transition-delay: 0s !important;
        }
        .fullscreen-menu.open .menu-links a:nth-child(1) { transition-delay: 0.05s, 0.05s, 0s; }
        .fullscreen-menu.open .menu-links a:nth-child(2) { transition-delay: 0.10s, 0.10s, 0s; }
        .fullscreen-menu.open .menu-links a:nth-child(3) { transition-delay: 0.15s, 0.15s, 0s; }
        .fullscreen-menu.open .menu-links a:nth-child(4) { transition-delay: 0.20s, 0.20s, 0s; }
        .fullscreen-menu.open .menu-links a:nth-child(5) { transition-delay: 0.25s, 0.25s, 0s; }
        .fullscreen-menu.open .menu-links a:nth-child(6) { transition-delay: 0.30s, 0.30s, 0s; }
        .fullscreen-menu.open .menu-links a:nth-child(7) { transition-delay: 0.35s, 0.35s, 0s; }
        .fullscreen-menu.open .menu-links a:nth-child(8) { transition-delay: 0.40s, 0.40s, 0s; }
        .fullscreen-menu .menu-link[aria-current="page"] {
            color: var(--color-accent);
            text-decoration: underline;
            text-underline-offset: 6px;
        }
        /* 覆寫原本 a:last-child 邊框樣式，改由獨立 .menu-cta-wrap 負責行動按鈕 */
        .fullscreen-menu .menu-links a:last-child {
            margin-top: 0;
            font-size: clamp(1.1rem, calc(var(--menu-fit) * 0.044), 1.85rem);
            font-style: italic;
            letter-spacing: normal;
            border: none;
            padding: 0.35rem 1rem;
        }
        .fullscreen-menu .menu-links a:last-child:hover { background: transparent; }
        .menu-cta-wrap {
            grid-column: 1 / -1;
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
            gap: 0.9rem 1.2rem;
            padding-top: 0.9rem;
            border-top: 1px solid rgba(249, 247, 243, 0.14);
        }
        .fullscreen-menu .menu-cta-primary,
        .fullscreen-menu .menu-cta-secondary {
            font-family: var(--font-body);
            font-style: normal;
            font-size: clamp(0.95rem, calc(var(--menu-fit) * 0.028), 1.15rem);
            letter-spacing: 0.16em;
            padding: 0.7rem 2rem;
            min-height: 46px;
            border-radius: 2px;
        }
        .fullscreen-menu .menu-cta-primary {
            background: var(--color-accent);
            color: #fff;
            border: 1px solid var(--color-accent);
        }
        .fullscreen-menu .menu-cta-primary:hover {
            background: #7a5f3f;
            color: #fff;
        }
        .fullscreen-menu .menu-cta-secondary {
            border: 1px solid rgba(249, 247, 243, 0.5);
            color: var(--color-bg);
        }
        .fullscreen-menu .menu-cta-secondary:hover {
            background: rgba(249, 247, 243, 0.12);
            color: var(--color-bg);
        }
        .fullscreen-menu.open .menu-cta-wrap .menu-link { transition-delay: 0.42s, 0.42s, 0s; }
        @media (max-width: 768px) {
            .menu-inner {
                grid-template-columns: 1fr;
                row-gap: 1.6rem;
            }
            .fullscreen-menu .menu-link { font-size: 1.3rem; }
        }
        @media (orientation: landscape) and (max-height: 500px) {
            .menu-inner { grid-template-columns: 1fr 1fr; row-gap: 0.8rem; }
            .fullscreen-menu .menu-links { display: flex; flex-direction: column; gap: 0.15rem; }
            .fullscreen-menu .menu-link { font-size: 1rem; padding: 0.2rem 0.6rem; }
            .menu-col-label { margin-bottom: 0.4rem; padding-bottom: 0.25rem; font-size: 0.72rem; }
        }
        .footer-grid { grid-template-columns: 1.7fr 1fr 1fr 1.25fr; gap: clamp(2rem, 4vw, 3.5rem); }
        .footer-connect .footer-subhead { margin-top: 1.5rem; }
        @media (min-width: 1025px) {
            .footer-links a { padding: 0.38rem 0; }
        }
        @media (max-width: 1024px) {
            .footer-grid { grid-template-columns: repeat(2, 1fr); gap: 2.5rem; }
            .footer-links a { padding: 0.65rem 0; }
        }
        @media (max-width: 768px) {
            .footer-grid { grid-template-columns: 1fr; gap: var(--spacing-md); }
        }
        /* NAV-UPGRADE:END */"""

GA4_TRACKING = """    <script>
        // 轉換追蹤（GA4 事件）＋ 導覽列／選單當前頁面高亮與下拉互動
        (function () {
            var cur = (location.pathname || '/').replace(/\\.html$/, '').replace(/\\/+$/, '') || '/';
            document.querySelectorAll('.nav-actions a[href], .fullscreen-menu a[href]').forEach(function (a) {
                var h = (a.getAttribute('href') || '').split('#')[0].split('?')[0];
                if (!h.startsWith('/')) return;
                var norm = h.replace(/\\.html$/, '').replace(/\\/+$/, '') || '/';
                if (norm === cur) a.setAttribute('aria-current', 'page');
            });
            var dd = document.querySelector('.nav-dropdown');
            var trg = dd && dd.querySelector('.nav-dropdown-trigger');
            if (trg && ['/guides', '/moses', '/fireworks', '/souvenirs', '/experiences'].indexOf(cur) !== -1) {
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

        # 1. 注入或更新 NAV-UPGRADE CSS（置於第一個 </style> 之前）
        if "/* NAV-UPGRADE:BEGIN */" in content:
            content = replace_once(
                content,
                r"        /\* NAV-UPGRADE:BEGIN \*/.*?/\* NAV-UPGRADE:END \*/",
                NAV_UPGRADE_CSS,
                "NAV-UPGRADE CSS",
                slug,
            )
        else:
            content = replace_once(
                content,
                r"</style>",
                f"\n{NAV_UPGRADE_CSS}\n    </style>",
                "主 </style>",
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
