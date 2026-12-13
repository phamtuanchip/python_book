"""API HTTP chỉ đọc (WSGI, thư viện chuẩn). Ghi dữ liệu chỉ đi qua CLI `so-nho nhap`.

GET /api/suc-khoe
GET /api/bao-cao?thang=YYYY-MM[&cua_hang=HM17]
GET /api/bat-thuong?thang=YYYY-MM
"""
from __future__ import annotations

import json
import sqlite3
from collections.abc import Callable, Iterable
from pathlib import Path
from urllib.parse import parse_qs

from so_nho import __version__
from so_nho.bao_cao import monthly_report, unusual_days
from so_nho.kho import connect
from so_nho.mo_hinh import InputError
from so_nho.nhap_csv import check_store

type WSGIApp = Callable[[dict, Callable], Iterable[bytes]]


def make_app(db_path: Path) -> WSGIApp:
    def app(environ: dict, start_response: Callable) -> Iterable[bytes]:
        status, payload = "200 OK", None
        headers = [("Content-Type", "application/json; charset=utf-8"),
                   ("X-Content-Type-Options", "nosniff"), ("Cache-Control", "no-store")]
        try:
            if environ["REQUEST_METHOD"] not in ("GET", "HEAD"):
                status, payload = "405 Method Not Allowed", {"loi": "API chỉ đọc"}
                headers.append(("Allow", "GET, HEAD"))
            else:
                payload = _route(environ.get("PATH_INFO", ""),
                                 parse_qs(environ.get("QUERY_STRING", "")), db_path)
                if payload is None:
                    status, payload = "404 Not Found", {"loi": "không có đường dẫn này"}
        except InputError as exc:
            status, payload = "400 Bad Request", {"loi": str(exc)}
        except sqlite3.Error:
            status, payload = "503 Service Unavailable", {"loi": "database tạm thời không dùng được"}
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        start_response(status, [*headers, ("Content-Length", str(len(body)))])
        return [b""] if environ["REQUEST_METHOD"] == "HEAD" else [body]

    return app


def _route(path: str, query: dict[str, list[str]], db_path: Path) -> object:
    if path == "/api/suc-khoe":
        return {"ok": True, "phien_ban": __version__}
    if path not in ("/api/bao-cao", "/api/bat-thuong"):
        return None
    month = query.get("thang", [""])[0]
    store = query.get("cua_hang", [None])[0]
    if store is not None:
        check_store(store)
    conn = connect(db_path, create=False)
    try:
        if path == "/api/bao-cao":
            return monthly_report(conn, month, store)
        return {"thang": month, "ngay": unusual_days(conn, month)}
    finally:
        conn.close()


def serve(db_path: Path, port: int) -> None:  # pragma: no cover - chạy mãi
    from wsgiref.simple_server import make_server

    with make_server("127.0.0.1", port, make_app(db_path)) as httpd:
        print(f"Sổ nhỏ API trên http://127.0.0.1:{port}/api/suc-khoe (Ctrl+C để dừng)")
        httpd.serve_forever()
