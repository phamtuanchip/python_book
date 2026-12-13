"""Một năm sau: bài kiểm tra Lan giao cho Minh ngày đầu — gói các bài học của cả sách.

Đầu vào cố tình "bẩn" như hồi tháng 3/2026: dòng nhập trùng, tên mặt hàng gõ
trên Mac (NFD) lẫn Windows (NFC), số tiền dạng chuỗi. Yêu cầu: tổng tháng 12/2026
phải ra đúng 70.000 đồng, chạy lại bao nhiêu lần cũng vậy (idempotent).
"""
import csv
import io
import unicodedata
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
goc = DATA.read_text(encoding="utf-8").rstrip("\n") + "\n"
# Thêm 2 dòng bẩn: A001 nhập trùng (tên ở dạng NFD) và A002 nhập trùng nguyên văn.
ban = goc + unicodedata.normalize("NFD", "A001,2026-12-01,Sách,45000\n") + "A002,2026-12-02,\"Vở, bút\",25000\n"


def doc_giao_dich(text: str) -> dict[str, dict[str, str]]:
    """Khóa theo txn_id: nhập trùng bao nhiêu lần cũng chỉ còn một (bài học Chương 22)."""
    rows: dict[str, dict[str, str]] = {}
    for row in csv.DictReader(io.StringIO(text)):
        row = {k: unicodedata.normalize("NFC", v) for k, v in row.items()}  # Chương 4
        rows.setdefault(row["txn_id"], row)
    return rows


def tong_theo_thang(rows: dict[str, dict[str, str]]) -> dict[str, Decimal]:
    tong: defaultdict[str, Decimal] = defaultdict(Decimal)
    for r in rows.values():
        tong[r["sold_on"][:7]] += Decimal(r["amount_vnd"])  # Chương 3: tiền là Decimal
    return dict(sorted(tong.items()))


so_dong_tho = sum(1 for _ in csv.DictReader(io.StringIO(ban)))
rows = doc_giao_dich(ban)
print(f"Dòng thô: {so_dong_tho}, giao dịch duy nhất: {len(rows)}")
danh_muc_tho = {r["category"] for r in csv.DictReader(io.StringIO(ban))}
print(f"Danh mục chưa chuẩn hóa: {len(danh_muc_tho)} (hai chữ 'Sách' khác byte)")
print("Danh mục sau NFC:", sorted({r["category"] for r in rows.values()}))
for thang, tong in tong_theo_thang(rows).items():
    print(f"  {thang}: {int(tong):>7,} đồng".replace(",", "."))

lan_1 = tong_theo_thang(doc_giao_dich(ban))
lan_2 = tong_theo_thang(doc_giao_dich(ban + ban.split("\n", 1)[1]))  # nhập lại mọi dòng
print("Idempotent (nhập hai lần cùng kết quả):", lan_1 == lan_2)
print("Tháng 12/2026 đúng 70.000:", lan_1["2026-12"] == Decimal(70_000))
print("Bài học float còn nguyên:", 0.1 + 0.2 == 0.3, "|", Decimal("0.1") + Decimal("0.2") == Decimal("0.3"))
