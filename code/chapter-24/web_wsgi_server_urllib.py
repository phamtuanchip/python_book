"""Chạy app WSGI trên server thật (wsgiref) ở một thread, gọi bằng urllib như một client.

Đây là kiểu "test tích hợp": đi qua socket, phân tích HTTP, dựng environ thật.
Lỗi 4xx/5xx được urllib ném thành HTTPError; ta đọc body JSON của nó.
"""
import json
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from wsgiref.simple_server import WSGIRequestHandler, make_server

from _bao_cao_app import TOKEN, app


class QuietHandler(WSGIRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass


httpd = make_server("127.0.0.1", 0, app, handler_class=QuietHandler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{httpd.server_port}"


def call(path: str, data: dict | None = None, token: str | None = None) -> None:
    req = Request(BASE + path, method="POST" if data is not None else "GET")
    if data is not None:
        req.data = json.dumps(data).encode()
        req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urlopen(req, timeout=5) as resp:
            status, ctype, body = resp.status, resp.headers["Content-Type"], resp.read()
    except HTTPError as err:  # 4xx/5xx vẫn có body
        status, ctype, body = err.code, err.headers["Content-Type"], err.read()
    print(f"{req.method} {path} -> {status} ({ctype})")
    print("   ", json.loads(body))


call("/api/suc-khoe")
call("/api/bao-cao?thang=2026-12")
call("/api/bao-cao?thang=2026-12%27%20OR%201=1")  # thử chèn: chỉ là chuỗi sai định dạng
call("/api/giao-dich", {"txn_id": "B1", "sold_on": "2026-12-20", "category": "Sách",
                        "amount_vnd": 50000}, token="doan-bua")
call("/api/giao-dich", {"txn_id": "B1", "sold_on": "2026-12-20", "category": "Sách",
                        "amount_vnd": 50000}, token=TOKEN)
call("/api/giao-dich", {"ghi_chu": "x" * 5000}, token=TOKEN)
call("/api/bao-cao?thang=2026-12")

httpd.shutdown()
httpd.server_close()
