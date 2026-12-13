"""Ứng dụng WSGI nhỏ dùng chung cho các ví dụ Chương 24: JSON API báo cáo doanh thu.

GET  /api/suc-khoe                 -> {"ok": true}
GET  /api/bao-cao?thang=YYYY-MM    -> báo cáo tháng
POST /api/giao-dich                -> thêm giao dịch (cần header Authorization)
"""
from __future__ import annotations

import csv
import hmac
import json
import re
from collections import defaultdict
from collections.abc import Callable, Iterable
from pathlib import Path
from urllib.parse import parse_qs

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
TOKEN = "chi-dung-trong-vi-du"  # thật: đọc từ biến môi trường / kho bí mật, không ghi vào code
MAX_BODY = 4096

type StartResponse = Callable[[str, list[tuple[str, str]]], object]


def load_sales() -> list[dict[str, object]]:
    with DATA.open(encoding="utf-8", newline="") as f:
        return [{**r, "amount_vnd": int(r["amount_vnd"])} for r in csv.DictReader(f)]


SALES = load_sales()


class HttpError(Exception):
    def __init__(self, status: str, message: str, headers: list[tuple[str, str]] | None = None):
        super().__init__(message)
        self.status, self.headers = status, headers or []


def report(month: str) -> dict[str, object]:
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise HttpError("400 Bad Request", "tham số thang phải có dạng YYYY-MM")
    groups: dict[str, int] = defaultdict(int)
    rows = [s for s in SALES if str(s["sold_on"]).startswith(month + "-")]
    for s in rows:
        groups[str(s["category"])] += int(s["amount_vnd"])  # type: ignore[arg-type]
    return {"thang": month, "so_giao_dich": len(rows),
            "tong_vnd": sum(groups.values()), "theo_hang_muc": dict(sorted(groups.items()))}


def _discard(stream, length: int, limit: int = 1 << 20) -> None:
    """Đọc bỏ body (tối đa 1 MiB) để client nhận được response thay vì kết nối bị cắt."""
    remaining = min(length, limit)
    while remaining > 0 and (chunk := stream.read(min(65536, remaining))):
        remaining -= len(chunk)


def add_sale(environ: dict) -> dict[str, object]:
    length = int(environ.get("CONTENT_LENGTH") or 0)
    if length > MAX_BODY:
        _discard(environ["wsgi.input"], length)
        raise HttpError("413 Content Too Large", f"body tối đa {MAX_BODY} byte")
    raw = environ["wsgi.input"].read(length)  # luôn đọc hết body trước khi trả lời
    auth = environ.get("HTTP_AUTHORIZATION", "")
    # compare_digest: thời gian so sánh không phụ thuộc vị trí ký tự sai đầu tiên.
    if not hmac.compare_digest(auth.encode(), f"Bearer {TOKEN}".encode()):
        raise HttpError("401 Unauthorized", "thiếu hoặc sai token",
                        [("WWW-Authenticate", "Bearer")])
    try:
        body = json.loads(raw)
        sale = {"txn_id": str(body["txn_id"]), "sold_on": str(body["sold_on"]),
                "category": str(body["category"]), "amount_vnd": int(body["amount_vnd"])}
    except (ValueError, KeyError, TypeError) as exc:
        raise HttpError("400 Bad Request", f"JSON không hợp lệ: {exc.__class__.__name__}")
    if any(s["txn_id"] == sale["txn_id"] for s in SALES):
        return {"them_moi": False, "txn_id": sale["txn_id"]}  # idempotent: gửi lại không nhân đôi
    SALES.append(sale)
    return {"them_moi": True, "txn_id": sale["txn_id"]}


def app(environ: dict, start_response: StartResponse) -> Iterable[bytes]:
    method, path = environ["REQUEST_METHOD"], environ.get("PATH_INFO", "")
    status, extra = "200 OK", []
    try:
        if path == "/api/suc-khoe":
            payload: object = {"ok": True}
        elif path == "/api/bao-cao":
            if method != "GET":
                raise HttpError("405 Method Not Allowed", "chỉ hỗ trợ GET", [("Allow", "GET")])
            query = parse_qs(environ.get("QUERY_STRING", ""))
            payload = report(query.get("thang", [""])[0])
        elif path == "/api/giao-dich":
            if method != "POST":
                raise HttpError("405 Method Not Allowed", "chỉ hỗ trợ POST", [("Allow", "POST")])
            payload = add_sale(environ)
            status = "201 Created" if payload["them_moi"] else "200 OK"
        else:
            raise HttpError("404 Not Found", "không có đường dẫn này")
    except HttpError as exc:
        status, extra, payload = exc.status, exc.headers, {"loi": str(exc)}
    except Exception:  # không bao giờ lộ traceback ra ngoài
        status, payload = "500 Internal Server Error", {"loi": "lỗi máy chủ"}
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    start_response(status, [("Content-Type", "application/json; charset=utf-8"),
                            ("Content-Length", str(len(body))),
                            ("X-Content-Type-Options", "nosniff"), *extra])
    return [body]
