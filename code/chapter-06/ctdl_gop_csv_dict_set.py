"""dict để cộng theo nhóm, set để phát hiện nhập trùng khi gộp hai tệp CSV.

Đây chính là lỗi của Lan ở chương 1: hai tệp xuất từ hai máy có chung vài
giao dịch, cộng tay thì bị tính hai lần.
"""
import csv
import io
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
tep_1 = DATA.read_text(encoding="utf-8")
# Tệp thứ hai (giả lập): xuất lại từ máy khác, trùng A002 và A003.
tep_2 = """txn_id,sold_on,category,amount_vnd
A002,2026-12-02,"Vở, bút",25000
A003,2027-01-01,Sách,30000
A004,2027-01-03,"Vở, bút",12000
"""

theo_ma: dict[str, dict[str, str]] = {}
da_gap: set[str] = set()
trung: list[str] = []
for ten, noi_dung in [("sales.csv", tep_1), ("may_mac.csv", tep_2)]:
    for dong in csv.DictReader(io.StringIO(noi_dung)):
        ma = dong["txn_id"]
        if ma in da_gap:                 # O(1) trung bình với set
            trung.append(f"{ma} ({ten})")
            continue
        da_gap.add(ma)
        theo_ma[ma] = dong

print("Giao dịch trùng bị bỏ qua:", trung)
print("Số giao dịch duy nhất:", len(theo_ma))

tong_theo_nhom: dict[str, Decimal] = {}
for dong in theo_ma.values():
    nhom = dong["category"]
    tong_theo_nhom[nhom] = tong_theo_nhom.get(nhom, Decimal(0)) + Decimal(dong["amount_vnd"])

print("\nDoanh thu theo nhóm (dict giữ thứ tự chèn):")
for nhom, tong in tong_theo_nhom.items():
    print(f"   {nhom:<8} {tong:>8,} đ")

thang_12 = sum(Decimal(d["amount_vnd"]) for d in theo_ma.values() if d["sold_on"].startswith("2026-12"))
print(f"\nTháng 12/2026: {thang_12:,} đ")

ma_1 = {d["txn_id"] for d in csv.DictReader(io.StringIO(tep_1))}
ma_2 = {d["txn_id"] for d in csv.DictReader(io.StringIO(tep_2))}
print("\nPhép toán tập hợp:")
print("   có ở cả hai tệp (&):", sorted(ma_1 & ma_2))
print("   chỉ ở tệp 1 (-):    ", sorted(ma_1 - ma_2))
print("   hợp (|):            ", sorted(ma_1 | ma_2))
print("   đúng một tệp (^):   ", sorted(ma_1 ^ ma_2))

print("\nKhóa dict phải hashable:")
try:
    {["Sách", 12]: 1}
except TypeError as loi:
    print("   TypeError:", loi)
print("   tuple thì được:", {("Sách", 12): 45000})
