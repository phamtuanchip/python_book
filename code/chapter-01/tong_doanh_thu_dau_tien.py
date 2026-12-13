"""Script đầu tiên của Lan: cộng doanh thu tháng 12/2026 từ sales.csv.

Đây là "lời hứa" của chương 1: vài dòng thư viện chuẩn thay cho một buổi
tối cộng tay trong Excel. Mọi chi tiết (csv, int, f-string) sẽ được giải
thích kỹ ở các chương sau.
"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"



def vnd(amount: int) -> str:
    """45000 -> '45.000 VND' (dấu chấm ngăn nghìn kiểu Việt Nam)."""
    return f"{amount:,} VND".replace(",", ".")


total = 0
with DATA.open(encoding="utf-8", newline="") as f:
    for row in csv.DictReader(f):
        if row["sold_on"].startswith("2026-12"):
            total += int(row["amount_vnd"])
            print(f"  {row['txn_id']}  {row['category']:<8} {vnd(int(row['amount_vnd'])):>11}")

print(f"Tổng tháng 12/2026: {vnd(total)}")
