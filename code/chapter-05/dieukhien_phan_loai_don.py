"""Rẽ nhánh: if/elif/else, so sánh nối chuỗi, giá trị "truthy" và biểu thức điều kiện.

Lan phân loại từng giao dịch của Hoa Mai theo số tiền để chị Hà xem
bao nhiêu đơn là "đơn nhỏ", bao nhiêu là "đơn lớn".
"""
from decimal import Decimal


def phan_loai(so_tien: Decimal) -> str:
    """Trả về nhãn của một giao dịch theo số tiền (VND)."""
    if so_tien < 0:
        return "hoàn tiền"
    elif so_tien == 0:
        return "bất thường (0 đồng)"
    elif 0 < so_tien < 50_000:          # so sánh nối chuỗi: 0 < x and x < 50_000
        return "đơn nhỏ"
    elif so_tien < 500_000:
        return "đơn vừa"
    else:
        return "đơn lớn"


def mo_ta_ghi_chu(ghi_chu: str | None) -> str:
    # None, "" đều "falsy": một điều kiện bắt cả hai trường hợp.
    return ghi_chu.strip() if ghi_chu else "(không có ghi chú)"


giao_dich = [
    ("A001", Decimal("45000"), "khách quen"),
    ("A002", Decimal("25000"), ""),
    ("A003", Decimal("30000"), None),
    ("B117", Decimal("1250000"), "  mua sỉ đầu năm học "),
    ("B118", Decimal("-45000"), "trả lại vở"),
    ("B119", Decimal("0"), None),
]

for ma, tien, ghi_chu in giao_dich:
    print(f"{ma}: {tien:>10,} đ  -> {phan_loai(tien):<20} {mo_ta_ghi_chu(ghi_chu)}")

print("\nGiá trị nào là falsy?")
for gia_tri in [0, 0.0, Decimal("0"), "", " ", [], [0], {}, None, "0"]:
    print(f"  bool({gia_tri!r:>14}) = {bool(gia_tri)}")

# 'and'/'or' trả về một trong hai toán hạng, không nhất thiết là True/False.
ten_cua_hang = "" or "Cửa hàng chưa đặt tên"
print("\n'' or 'Cửa hàng chưa đặt tên' ->", repr(ten_cua_hang))
print("'17' and 'Hoa Mai'          ->", repr("17" and "Hoa Mai"))
