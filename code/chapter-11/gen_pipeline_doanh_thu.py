"""Pipeline generator: đọc -> phân tích -> lọc -> cộng, từng dòng một.

Ghi vết để thấy tính "lười": dòng thứ hai chưa được đọc khi dòng thứ
nhất đã đi hết pipeline. Dữ liệu là code/data/sales.csv của sách.
"""
import csv
from collections.abc import Iterable, Iterator
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"


def doc_dong(duong_dan: Path) -> Iterator[dict[str, str]]:
    with duong_dan.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            print(f"  đọc   {row['txn_id']}")
            yield row
    print("  (đã đóng file)")


def phan_tich(rows: Iterable[dict[str, str]]) -> Iterator[tuple[str, str, int]]:
    for r in rows:
        print(f"  tách  {r['txn_id']}")
        yield r["txn_id"], r["sold_on"][:7], int(r["amount_vnd"])


def loc_thang(gd: Iterable[tuple[str, str, int]], thang: str) -> Iterator[int]:
    for ma, t, tien in gd:
        if t == thang:
            print(f"  giữ   {ma}")
            yield tien


pipeline = loc_thang(phan_tich(doc_dong(DATA)), "2026-12")
print("đã dựng pipeline, chưa đọc dòng nào:", type(pipeline).__name__)
print("tổng tháng 12/2026:", sum(pipeline))

# Generator expression: cùng pipeline, viết gọn, vẫn lười
with DATA.open(encoding="utf-8", newline="") as f:
    tong = sum(int(r["amount_vnd"]) for r in csv.DictReader(f) if r["sold_on"].startswith("2026-12"))
print("bằng generator expression:", tong)

# Bẫy: trả generator ra ngoài khối with -> file đã đóng khi bắt đầu đọc
def doc_sai(duong_dan: Path):
    with duong_dan.open(encoding="utf-8") as f:
        return (dong for dong in f)

try:
    next(doc_sai(DATA))
except ValueError as exc:
    print("ValueError:", exc)
