"""Kho dữ liệu SQLite: schema có phiên bản, nhập idempotent trong một transaction, truy vấn báo cáo."""
from __future__ import annotations

import hashlib
import sqlite3
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path

from so_nho.mo_hinh import ConflictError, InputError, Sale

SCHEMA_VERSION = 1
SCHEMA = """
CREATE TABLE IF NOT EXISTS sales (
    store_id   TEXT    NOT NULL,
    txn_id     TEXT    NOT NULL,
    sold_on    TEXT    NOT NULL,
    category   TEXT    NOT NULL,
    amount_vnd INTEGER NOT NULL CHECK (amount_vnd BETWEEN 1 AND 1000000000),
    PRIMARY KEY (store_id, txn_id)
) STRICT;
CREATE INDEX IF NOT EXISTS idx_sales_day ON sales (sold_on, store_id);
CREATE TABLE IF NOT EXISTS imports (
    id          INTEGER PRIMARY KEY,
    store_id    TEXT    NOT NULL,
    sha256      TEXT    NOT NULL,
    inserted    INTEGER NOT NULL,
    duplicates  INTEGER NOT NULL
) STRICT;
"""
INSERT = """
INSERT INTO sales (store_id, txn_id, sold_on, category, amount_vnd) VALUES (?, ?, ?, ?, ?)
ON CONFLICT (store_id, txn_id) DO NOTHING
RETURNING 1
"""


def connect(db_path: Path, *, create: bool = True) -> sqlite3.Connection:
    """Mở kết nối; tạo/nâng schema nếu cần. create=False: báo lỗi nếu file chưa có."""
    if not create and not db_path.is_file():
        raise InputError(f"chưa có database {db_path.name}; hãy chạy lệnh nhap trước")
    conn = sqlite3.connect(db_path, timeout=5, autocommit=True)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA foreign_keys=ON")
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    if version > SCHEMA_VERSION:
        conn.close()
        raise InputError(f"database có schema v{version}, bản này chỉ hiểu tới v{SCHEMA_VERSION}")
    if version < SCHEMA_VERSION:
        with transaction(conn):
            for stmt in _statements(SCHEMA):
                conn.execute(stmt)
            conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
    return conn


def _statements(script: str) -> Iterator[str]:
    # executescript() tự COMMIT trước khi chạy, phá transaction của ta -> tách từng câu.
    for stmt in script.split(";"):
        if stmt.strip():
            yield stmt


@contextmanager
def transaction(conn: sqlite3.Connection) -> Iterator[None]:
    """BEGIN IMMEDIATE: giành khóa ghi ngay từ đầu, tránh hai tiến trình cùng 'đọc rồi ghi'."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    else:
        conn.execute("COMMIT")


def import_sales(conn: sqlite3.Connection, sales: Iterable[Sale],
                 source_bytes: bytes = b"") -> dict[str, int]:
    """Nhập idempotent: dòng mới -> ghi; trùng y hệt -> đếm; trùng khóa khác nội dung -> hủy cả lượt."""
    inserted = duplicates = 0
    store_ids: set[str] = set()
    with transaction(conn):
        for sale in sales:
            store_ids.add(sale.store_id)
            row = sale.as_row()
            if conn.execute(INSERT, row).fetchone():
                inserted += 1
                continue
            old = conn.execute(
                "SELECT store_id, txn_id, sold_on, category, amount_vnd FROM sales "
                "WHERE store_id = ? AND txn_id = ?", row[:2]).fetchone()
            if old != row:
                raise ConflictError(
                    f"{sale.store_id}/{sale.txn_id}: đã lưu {old[2:]}, file ghi {row[2:]}; "
                    "đã hủy toàn bộ lượt nhập")
            duplicates += 1
        if source_bytes:
            conn.execute(
                "INSERT INTO imports (store_id, sha256, inserted, duplicates) VALUES (?, ?, ?, ?)",
                (",".join(sorted(store_ids)), hashlib.sha256(source_bytes).hexdigest(),
                 inserted, duplicates))
    return {"inserted": inserted, "duplicates": duplicates}


def rows_between(conn: sqlite3.Connection, start: str, end: str,
                 store_id: str | None = None) -> list[tuple[str, str, str, int]]:
    """(store_id, sold_on, category, amount_vnd) với start <= sold_on < end."""
    sql = ("SELECT store_id, sold_on, category, amount_vnd FROM sales "
           "WHERE sold_on >= ? AND sold_on < ?")
    params: tuple[str, ...] = (start, end)
    if store_id is not None:
        sql += " AND store_id = ?"
        params += (store_id,)
    return conn.execute(sql + " ORDER BY sold_on, store_id, txn_id", params).fetchall()
