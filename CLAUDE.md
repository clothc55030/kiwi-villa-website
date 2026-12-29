# CLAUDE.md - 澎湖期遇度假會館網站專案

請您**永遠使用繁體中文回覆我**

## 專案概述

澎湖期遇度假會館 (Kiwi Villa) 官方網站 — 一個**純靜態、無建置系統**的民宿官網，專注於效能、使用者體驗、SEO 與單人低維護成本。

- **網站域名**: `https://www.kiwi-villa.com`（`book.kiwi-villa.com` 由 Cloudflare Redirect Rule 301 轉址至奧丁丁訂房頁）
- **專案類型**: 純靜態網站（HTML / CSS / JS，無 npm／無建置打包）
- **主要語言**: 繁體中文 (zh-TW)
- **部署平台**: Cloudflare Pages（自 GitHub `main` 自動部署；舊 GitHub Pages 與 `public/CNAME` 已於 2026-12 移除）

### ⚠️ 架構限制（嚴格遵守）
- ❌ 不得加入任何後端功能（Node.js、PHP、Python 伺服器等）、伺服器端資料庫、需伺服器處理的表單或 API
- ❌ **不使用任何前端建置系統**（無 npm / webpack / Vite / Astro 打包）；直接編輯靜態檔即可部署
- ✅ 僅使用前端技術與第三方前端服務（Google Fonts、GA4、Elfsight 評論牆、澎管處 YouTube 直播）。Font Awesome 已於 2026-11 拿掉，圖示一律採內嵌 SVG

## 真實架構（2026-12 更新，以此為準）

- **全站雙層外部共用 CSS（無建置）**：
  - `public/assets/common.css`（14 個主內容頁全面載入）：收攏全站共用殼層樣式（`html { font-synthesis: weight; }`、`.icon`、`.noise-overlay`、頂部導覽列與「澎湖攻略 ▾」下拉選單、兩欄全螢幕選單 `.fullscreen-menu`、手機底部浮動 CTA `.mobile-cta-bar`、四欄響應式頁尾 `footer`、`.no-js .reveal-up` / `.reveal-up`、`prefers-reduced-motion`）。
  - `public/assets/subpage.css`（6 個新內頁載入：`private-villa`、`guides`、`fireworks`、`car-rental`、`souvenirs`、`experiences`）：收攏攻略與包棟內頁共用的設計系統（`:root`、`.page-hero`、`.content-section`、`.card`、`.surface-card`、`.grid-*`、`.villa-table`、`.photo-grid`、`.avail-*`、`.faq-*`、`.dark-cta`、`.related-*`）。
  - **更新外部 CSS 必須遞增連結上的 `?v=YYYYMMDD` 版本參數**（`/assets/*` 在 `_headers` 設為一年 `immutable` 快取）。
  - **頁尾底色保留原設計**：`index.html` 與 `rooms.html` 的 `:root` 維持 `--color-text: #1A1A1A`（頁尾吃 `var(--color-text)` 故維持深黑 `#1A1A1A`），其餘 12 頁維持 `#162431`（使用者明確要求頁尾底色不變，切勿擅改）。
- **各頁局部 CSS 與內聯 JS**：
  - 舊 8 頁（`index`, `intro`, `rooms`, `location`, `reviews`, `moses`, `faq`, `policy`）各自保留自己的 `:root` 與頁面專屬 `<style>`（例如首頁 `nav { color: white }` 與 `.logo-img` 反白濾鏡、`rooms` 輪播燈箱、`location` 地圖樣式、`moses` 潮汐時間軸）。
  - 頁面互動 JS（捲動進場、3 秒 reveal 安全兜底、nav 滾動變色、全螢幕選單開關）維持內聯在各頁，避免外部 JS 載入失敗觸發 reveal 隱形問題。
- **共用 HTML 區塊單一來源**：
  - 14 個主內容頁的頂部導覽列（`NAV_ACTIONS`）、`noscript` 導覽、兩欄全螢幕選單（`FULLSCREEN_MENU`）、四欄頁尾（`FOOTER`）、手機浮動 CTA（`MOBILE_CTA_BAR`）、GA4 點擊追蹤與當前頁高亮腳本，皆由 **`tools/sync_shared_blocks.py`** 統一同步。改完共用 HTML 一律執行 `python tools/sync_shared_blocks.py`。
- **Cloudflare 安全與快取設定**：
  - SSL 模式為 `Full (Strict)`；HSTS 為 **1 年（`max-age=31536000; includeSubDomains; preload`）**，已同步寫入 `public/_headers`。
  - 啟用免費 WAF Custom Rule 攔截 `.php` / `.env` / `/wp-*` / `/.git` 等惡意掃描。
  - `_headers` 採每頁獨立 `Cache-Control`（1 小時）與 `/assets/*`、`/images/*`、`/js/*` 一年 `immutable`，絕不將 `Cache-Control` 放進 `/*`。`*.pages.dev` 送 `X-Robots-Tag: noindex`。
  - CSP 保留 `'unsafe-inline'`（因內聯腳本與樣式），已移除 `'unsafe-eval'`；`frame-src` 放行 Elfsight 與 `youtube-nocookie.com`。

### 🚨 reveal 陷阱（修改前必讀）
全站內文包在 `.reveal-up`（預設 `opacity: 0`）。目前已設三重防禦：`<html>` 預設 `no-js` 並有 `.no-js .reveal-up { opacity: 1 !important; }`、`<noscript>` 兜底、以及各頁內聯 JS 的 3 秒超時強制 `.active` 兜底。請勿移除上述任何一層防禦。

### 🚨 檔案截斷陷阱（大改動後必驗）
長 HTML 檔曾發生尾端被截斷導致 JSON-LD 壞掉、手機浮動 CTA 遺失。每次提交前務必執行 `python tools/verify_site_integrity.py`（pre-commit hook 與 GitHub Actions CI 均會自動執行）。

## 檔案結構

```
/
├── public/                                       # Cloudflare Pages 部署根目錄
│   ├── index.html / intro.html / rooms.html / private-villa.html
│   ├── location.html / reviews.html / faq.html / policy.html
│   ├── guides.html / moses.html / fireworks.html / car-rental.html / souvenirs.html / experiences.html  # 14 個主要內容頁
│   ├── wantai.html                               # 萬泰名產代訂（住客工具頁 /wantai，noindex，不在導覽與 sitemap）
│   ├── 404.html                                  # 錯誤頁（獨立內聯樣式，資源一律絕對路徑）
│   ├── assets/                                   # common.css, subpage.css, manifest.json, og-*.jpg (14 頁全專屬), tide-*.json
│   ├── images/                                   # WebP 圖片（房型照 1008/1600/2400 三寬度；wantai/ 由工具產生）
│   ├── _headers / _redirects / robots.txt / sitemap.xml / llms.txt
├── tools/                                        # 內部維護與自動化腳本（不發布至線上）
│   ├── verify_site_integrity.py                  # 全站 12 項完整性、FAQ 同步與事實／車行隱私防呆檢查（pre-commit & CI）
│   ├── sync_shared_blocks.py                     # 14 頁共用導覽、選單、頁尾、浮動列、GA4 與 common.css 版本同步
│   ├── generate-og-images.py                     # 專屬 1200×630 OG 分享圖批次產圖工具（需 uv run --with pillow）
│   ├── update-tide-data.py / 更新潮汐資料.bat      # 每年 12 月抓澎管處次年摩西分海潮汐（含跨月連續性與星期自動校正）
│   ├── make-location-map.py                      # 內政部村里界產生 location.html inline SVG 澎湖地圖
│   ├── room-photo.py                             # 房型照三寬度縮圖轉 WebP 工具
│   ├── update-wantai-catalog.py                  # 萬泰名產商品圖文同步工具
│   └── preview_server.py                         # 本地模擬乾淨網址與 404 預覽伺服器
└── CLAUDE.md                                     # 本專案規範（不發布至線上）
```

## 官方經營事實（2026-12 站主最新確認，全站須一致）

更改以下任一資訊時，務必同步更新對應 HTML 與 `public/llms.txt`（多數項目已納入 `verify_site_integrity.py` 自動把關）：

- **基本資料**：期遇度假會館 Kiwi Villa｜澎湖縣馬公市西衛里 347 號（880）｜電話 **`0933-636-373`**（`+886-933-636-373`）｜民宿登記證：**`澎湖縣第734號民宿`**｜GPS：`23.5868758, 119.5818157`
- **官方認證**：交通部觀光署**「好客民宿」**與**「自行車友善旅宿」**雙認證（呈現於首頁介紹段、`LodgingBusiness` JSON-LD `award`、`intro.html`、`llms.txt`）
- **房型與平日起價（4 處必同步）**：豪華家庭房附浴缸 `5,600`（201）、高級四人房附陽台 `5,200`（203）、奢華四人房附陽台 `5,600`（205）、高級雙床房附陽台 `3,000`（301/302）、高級三人房附陽台 `4,200`（303）、高級雙人房附陽台 `3,000`（305/306/307）。一律寫「平日 NT$… 起」，不要改回淡／旺季兩段式。
- **房內與設施**：每間客房皆無海景但有落地窗與私人陽台；附冰箱、熱水壺、吹風機、TOTO 衛浴與免治馬桶、大金冷氣、100 支天絲棉床組、電動遮光簾、雙層**中空**靜音氣密窗、**法國密碼 Mimare** 植萃無矽靈沐浴品（不寫「保證純天然」，不寫拖鞋）。無洗衣服務、無嬰兒床、可開收據（不寫統編發票）。
- **頂樓戶外戲水池（3m × 6m）**：**4–10 月開放（10:00–22:00）；11–3 月冬季不開放**。
- **入住／退房與安靜時間**：入住 `15:00–20:00`（更晚請提前聯繫），退房 `11:00` 前；全站夜間安靜時間統一為 **`23:00–08:00`**。
- **加人與加床**：**未滿 12 歲（0–11 歲）**兒童不佔床 `NT$500／晚`；**滿 12 歲（含）以上**須加床入住，加沙發床 `NT$1,000／晚`（雙人房不提供加床，其餘房型限加 1 張床）。
- **訂金與取消條款（`policy.html`）**：訂金 50%、14 天以上退 90% 等現行條款與免責條款由站主指示**暫維持現狀，勿擅改**。
- **禁項**：全面禁菸（含電子煙）、禁寵、禁烤肉（包棟亦禁，可安排外燴）、禁打麻將（大理石桌面）、禁帶**榴槤**進房。
- **包棟**：15 人起、全館 9 房最多 25 人，主人自住館內，須 LINE 確認；專屬頁面 `/private-villa`。
- **早餐**：依方案提供（`8:30–10:00`），老闆娘手作澎湖特色早餐與在地排隊早餐每天穿插（勿寫成天天手作；早班出海前晚 21:00 前告知可改外帶）。
- **接駁、租車與代訂**：無接送機；配合車行汽機車 2027 價目表與一鍵 LINE 預約表單見 `/car-rental`（5–9 人座汽車 `$1,300–3,500/日`、機車 `$350–400/天`，享機場／碼頭免費往返接駁、甲租乙還、市區周邊免費送行李至民宿；租期一天內僅單趟接或送且行李自理、早上 09:00 前還車行李自理）。**嚴格隱私守則：全站任何公開檔案、註解與 JSON-LD 絕不公開合作車行名稱與聯絡電話，統一稱「期遇配合車行」並導向期遇官方 LINE（`@kiwivilla`），已納入 `verify_site_integrity.py` 自動稽核**。機票／船票／行程散客建議自行於官網或 Klook 比價（`/experiences` 預留 `KLOOK_LINKS` 集中管理分潤網址）；**團體出遊或連假等熱門日期**有配合在地旅行社可協助代訂（請加 LINE 諮詢）。
- **交通路線**：距馬公市區／南海遊客中心約 9 分鐘（3.5 公里）、澎湖機場約 12 分鐘（8.5 公里，走 **204 縣道**接中華路往西衛）、奎壁山摩西分海約 18 分鐘（12 公里，經東衛接 **202 縣道**轉**澎 14 鄉道**往北寮）、步行海邊約 8 分鐘、距澎科大 1.4 公里、全家便利商店約 600 公尺。
- **2027 年度活動**：
  - 摩西分海潮汐已更新至 2027（`assets/tide-2027.json`，保留 `tide-2026.json` 跨年過渡；`moses.html` 統一用台灣時區 UTC+8）。
  - 2027 澎湖國際海上花火節（25 周年）：**2027/5/3（一）開幕 — 7/1（四）閉幕，共 18 場**（觀音亭主會場 12 場＋西嶼 5/20、湖西 6/3、望安 6/10、吉貝 6/17、七美 6/24、白沙 6/28 共 6 場限定場；開幕／閉幕 12 分鐘煙火＋10 分鐘無人機，其餘場次 10 分鐘煙火＋10 分鐘無人機）。

## 技術與內容細節守則

- **社群分享圖（`og:image`）**：14 個主內容頁現已全數配置專屬 `1200×630` JPEG（`assets/og-<slug>.jpg`，不可用 WebP，避免 LINE 預覽失效）。新增頁面可用 `uv run --with pillow python tools/generate-og-images.py` 產出。
- **字體與圖示**：只載入 Google Fonts 的 `Cormorant Garamond`、`Inter` 與 `LXGW WenKai TC 400`，中文內文用裝置系統字體（勿加回 Noto Sans TC）。圖示一律用內嵌 SVG `<svg class="icon" ...>`。
- **位置頁地圖（`/location`）**：由 `tools/make-location-map.py` 產出 inline SVG 寫在 `MAP:BEGIN/END` 之間（勿手改、勿嵌入 Google 地圖、勿自行加回政府資料來源顯名文字）。
- **萬泰名產代訂頁（`/wantai`）**：純前端住客工具頁（`noindex`、不在導覽與 sitemap、不列酒類符合菸酒管理法），改價改 `RAW`、同步商品圖文跑 `tools/update-wantai-catalog.py`。
- **GA4 轉換追蹤**：各頁追蹤 `booking_click`、`line_click`、`phone_click`、`affiliate_click`（Klook）。（待辦：可聯繫奧丁丁客服於 OwlNest 訂房頁安裝 `G-RM6FLC5GW1` 以開通跨網域成交歸因。）

## 常用命令

```bash
# 1. 本地預覽（支援乾淨網址 /fireworks、/rooms 與 404 模擬）
python tools/preview_server.py

# 2. 同步全站 14 頁共用導覽、選單、頁尾、手機浮動列、GA4 與 common.css 連結
python tools/sync_shared_blocks.py

# 3. 提交前全站完整性、FAQ 同步與事實防呆驗證（pre-commit hook 與 CI 跑同一支）
python tools/verify_site_integrity.py

# 4. 批次產出專屬社群分享圖（需透過 uv 執行，不污染系統 Python）
uv run --with pillow python tools/generate-og-images.py
```

**注意**：改了任何公開頁後，若日期跨日請同步更新 `public/sitemap.xml` 對應頁面的 `<lastmod>`，否則 CI 檢查會攔截。

---

*最後更新：2026-12-29（新增 `/car-rental` 配合車行 2027 汽機車價目與線上預約頁並同步全站 14 頁導覽與車行隱私防呆稽核；抽離 `common.css`／`subpage.css` 瘦身約 9,858 行、全站 14 頁皆配專屬 OG 圖、上線 2027 摩西潮汐與 2027 花火節 25 周年 18 場官方時刻表、並完成 Cloudflare SSL/HSTS/WAF 安全強化）*
