#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
澎湖期遇度假會館 (Kiwi Villa) - 模擬 Cloudflare Pages 乾淨網址的本地預覽伺服器
支援：
1. 無 .html 後綴乾淨網址（/private-villa -> public/private-villa.html）
2. 讀取 public/_redirects 處理房號 302 與舊網址 301 重導向
3. 找不到頁面時回傳 HTTP 404 與 public/404.html
"""

import argparse
import functools
import http.server
import os
import posixpath
import socketserver
import sys
from urllib.parse import unquote

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


def load_redirects(public_dir):
    redirects = {}
    path = os.path.join(public_dir, "_redirects")
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                parts = s.split()
                if len(parts) >= 2:
                    code = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 301
                    redirects[parts[0]] = (parts[1], code)
    return redirects


class CleanUrlHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, directory=None, redirects=None, **kwargs):
        self.redirects = redirects or {}
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self):
        raw_path, _, query = self.path.partition("?")
        clean_path = posixpath.normpath(unquote(raw_path))
        if raw_path.endswith("/") and clean_path != "/":
            clean_path_slash = clean_path + "/"
        else:
            clean_path_slash = clean_path

        # 1. 檢查 _redirects（優先完整匹配含尾斜線）
        for candidate in (clean_path_slash, clean_path):
            if candidate in self.redirects:
                target, code = self.redirects[candidate]
                self.send_response(code)
                self.send_header("Location", target)
                self.end_headers()
                return

        # 2. 對應無後綴乾淨網址至 .html
        if clean_path == "/":
            self.path = "/index.html"
        elif "." not in posixpath.basename(clean_path):
            html_rel = clean_path.lstrip("/") + ".html"
            if os.path.isfile(os.path.join(self.directory, html_rel)):
                self.path = "/" + html_rel + (f"?{query}" if query else "")

        # 3. 檢查實體檔案是否存在；不存在回 404.html
        fs_path = self.translate_path(self.path)
        if not os.path.exists(fs_path) or os.path.isdir(fs_path):
            not_found = os.path.join(self.directory, "404.html")
            if os.path.isfile(not_found):
                with open(not_found, "rb") as f:
                    data = f.read()
                self.send_response(404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

        super().do_GET()

    def log_message(self, fmt, *args):
        # 簡化靜態預覽輸出
        pass


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    parser = argparse.ArgumentParser(description="Kiwi Villa Clean-URL Preview Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8088)
    args = parser.parse_args()

    workspace = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    public_dir = os.path.join(workspace, "public")
    redirects = load_redirects(public_dir)
    handler = functools.partial(CleanUrlHandler, directory=public_dir, redirects=redirects)

    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"Kiwi Villa 預覽伺服器已啟動：http://{args.host}:{args.port}/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
