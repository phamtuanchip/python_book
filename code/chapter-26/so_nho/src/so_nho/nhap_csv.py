"""Đọc và kiểm tra file CSV `txn_id,sold_on,category,amount_vnd` của một cửa hàng.

Nguyên tắc: hoặc cả file hợp lệ, hoặc báo lỗi kèm số dòng — không bao giờ trả về nửa file.
"""
from __future__ import annotations

import csv
import io
import re
import unicodedata
from datetime import date
from pathlib import Path

from so_nho.mo_hinh import MAX_AMOUNT, InputError, Sale

FIELDS = ["txn_id", "sold_on", "category", "amount_vnd"]
MAX_BYTES = 2_000_000
STORE_RE = re.compile(r"[A-Z0-9]{2,16}")
TXN_RE = re.compile(r"[A-Za-z0-9_-]{1,32}")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
AMOUNT_RE = re.compile(r"\d{1,10}")


def check_store(store_id: str) -> str:
    if not STORE_RE.fullmatch(store_id):
        raise InputError(f"mã cửa hàng không hợp lệ: {store_id!r} (vd. HM17)")
    return store_id


def parse_csv(path: Path, store_id: str) -> list[Sale]:
    check_store(store_id)
    with path.open("rb") as f:
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise InputError(f"{path.name}: file vượt quá {MAX_BYTES:,} byte".replace(",", "."))
    try:
        text = data.decode("utf-8-sig")  # chấp nhận BOM do Excel thêm vào
    except UnicodeDecodeError as exc:
        raise InputError(f"{path.name}: không phải UTF-8 (byte {exc.start})") from exc
    reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
    if reader.fieldnames != FIELDS:
        raise InputError(f"{path.name}: header phải là {','.join(FIELDS)}")
    sales: list[Sale] = []
    seen: set[str] = set()
    try:
        for row in reader:
            sales.append(_parse_row(row, reader.line_num, seen))
    except InputError as exc:
        raise InputError(f"{path.name}: {exc}") from None
    except csv.Error as exc:
        raise InputError(f"{path.name}: dòng {reader.line_num}: CSV hỏng ({exc})") from exc
    return [Sale(store_id, *s) for s in sales]


def _parse_row(row: dict, line: int, seen: set[str]) -> tuple[str, date, str, int]:
    if None in row or any(row.get(k) is None for k in FIELDS):
        raise InputError(f"dòng {line}: thiếu hoặc thừa cột")
    txn_id, sold_on, category, amount = (row[k].strip() for k in FIELDS)
    if not TXN_RE.fullmatch(txn_id):
        raise InputError(f"dòng {line}: mã giao dịch không hợp lệ {txn_id!r}")
    if txn_id in seen:
        raise InputError(f"dòng {line}: mã giao dịch {txn_id} lặp lại trong cùng file")
    seen.add(txn_id)
    if not DATE_RE.fullmatch(sold_on):
        raise InputError(f"dòng {line}: ngày phải có dạng YYYY-MM-DD, nhận {sold_on!r}")
    try:
        when = date.fromisoformat(sold_on)
    except ValueError as exc:
        raise InputError(f"dòng {line}: ngày không tồn tại {sold_on!r}") from exc
    # NFC: "Sách" gõ trên Mac (NFD) và Windows (NFC) phải là MỘT hạng mục (xem Chương 4).
    category = unicodedata.normalize("NFC", category)
    if not 1 <= len(category) <= 80:
        raise InputError(f"dòng {line}: hạng mục rỗng hoặc dài quá 80 ký tự")
    if not AMOUNT_RE.fullmatch(amount) or not 1 <= int(amount) <= MAX_AMOUNT:
        raise InputError(f"dòng {line}: số tiền phải là số nguyên VND từ 1 tới 1 tỷ, nhận {amount!r}")
    return txn_id, when, category, int(amount)
