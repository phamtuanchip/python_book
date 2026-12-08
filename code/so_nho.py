from __future__ import annotations

import argparse
from collections import defaultdict
from contextlib import closing
import csv
from dataclasses import dataclass
from datetime import date
import io
import json
from pathlib import Path
import re
import sqlite3
import sys

FIELDS = ["txn_id", "sold_on", "category", "amount_vnd"]
MAX_BYTES = 2_000_000
MAX_AMOUNT = 1_000_000_000
SCHEMA = """
CREATE TABLE IF NOT EXISTS sales (
    txn_id TEXT PRIMARY KEY NOT NULL,
    sold_on TEXT NOT NULL,
    category TEXT NOT NULL,
    amount_vnd INTEGER NOT NULL CHECK(amount_vnd BETWEEN 1 AND 1000000000)
)
"""


class InputError(ValueError):
    """Lỗi đầu vào có thể sửa và thử lại."""


@dataclass(frozen=True)
class Sale:
    txn_id: str
    sold_on: date
    category: str
    amount_vnd: int

    def as_row(self) -> tuple[str, str, str, int]:
        return (self.txn_id, self.sold_on.isoformat(), self.category, self.amount_vnd)


def parse_csv(path: Path) -> list[Sale]:
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise InputError("Tệp vượt quá 2 MB")
    rows = []
    with io.StringIO(data.decode("utf-8-sig"), newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if reader.fieldnames != FIELDS:
            raise InputError("Header phải là txn_id,sold_on,category,amount_vnd")
        for row in reader:
            line = reader.line_num
            if None in row or any(row[key] is None for key in FIELDS):
                raise InputError(f"Dòng {line}: thiếu hoặc thừa trường")
            txn_id, sold_on, category, amount = (row[key].strip() for key in FIELDS)
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", txn_id) or not 1 <= len(category) <= 80:
                raise InputError(f"Dòng {line}: ID hoặc hạng mục không hợp lệ")
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", sold_on):
                raise InputError(f"Dòng {line}: ngày phải có dạng YYYY-MM-DD")
            try:
                when = date.fromisoformat(sold_on)
            except ValueError as exc:
                raise InputError(f"Dòng {line}: ngày không tồn tại") from exc
            if not re.fullmatch(r"[0-9]{1,10}", amount) or not 1 <= int(amount) <= MAX_AMOUNT:
                raise InputError(f"Dòng {line}: số tiền phải là số nguyên VND dương, tối đa 1 tỷ")
            rows.append(Sale(txn_id, when, category, int(amount)))
    return rows


def import_sales(db_path: Path, source: Path) -> dict[str, int]:
    rows = parse_csv(source)
    inserted = duplicates = 0
    with closing(sqlite3.connect(db_path, timeout=5, isolation_level=None)) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            db.execute(SCHEMA)
            for sale in rows:
                values = sale.as_row()
                previous = db.execute(
                    "SELECT txn_id, sold_on, category, amount_vnd FROM sales WHERE txn_id=?",
                    (sale.txn_id,),
                ).fetchone()
                if previous == values:
                    duplicates += 1
                elif previous is not None:
                    raise InputError(f"ID xung đột: {sale.txn_id}; đã hủy lượt nhập")
                else:
                    db.execute("INSERT INTO sales VALUES (?, ?, ?, ?)", values)
                    inserted += 1
        except BaseException:
            db.rollback()
            raise
        else:
            db.commit()
    return {"inserted": inserted, "duplicates": duplicates}


def month_bounds(month: str) -> tuple[str, str]:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}", month):
        raise InputError("Tháng phải có dạng YYYY-MM")
    try:
        start = date.fromisoformat(month + "-01")
        if start.month == 12:
            end = date(start.year + 1, 1, 1)
        else:
            end = date(start.year, start.month + 1, 1)
    except ValueError as exc:
        raise InputError("Tháng nằm ngoài phạm vi") from exc
    return start.isoformat(), end.isoformat()


def report(db_path: Path, month: str) -> dict:
    bounds = month_bounds(month)
    if not db_path.is_file():
        raise InputError("Chưa có database; hãy nhập tệp trước")
    groups: dict[str, int] = defaultdict(int)
    count = total = 0
    with closing(sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        for category, amount in db.execute(
            "SELECT category, amount_vnd FROM sales WHERE sold_on >= ? AND sold_on < ?", bounds
        ):
            groups[category] += amount
            count += 1
            total += amount
    return {"month": month, "count": count, "total_vnd": total, "by_category": dict(sorted(groups.items()))}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Sổ nhỏ: nhập CSV và báo cáo VND")
    parser.add_argument("--db", type=Path, required=True, help="Đường dẫn SQLite")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("import", help="Nhập một tệp giao dịch").add_argument("source", type=Path)
    commands.add_parser("report", help="Báo cáo theo tháng").add_argument("month")
    args = parser.parse_args(argv)
    try:
        if args.action == "import":
            if args.db.resolve() == args.source.resolve():
                raise InputError("CSV nguồn và database phải là hai tệp khác nhau")
            result = import_sales(args.db, args.source)
        else:
            result = report(args.db, args.month)
    except (InputError, OSError, UnicodeError, csv.Error, sqlite3.Error) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
