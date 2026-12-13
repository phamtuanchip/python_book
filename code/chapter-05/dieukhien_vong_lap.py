"""Vòng lặp: for trên iterable, range, enumerate, zip(strict=True), while,
break/continue và mệnh đề else của vòng lặp.
"""
from decimal import Decimal

ma_hang = ["SGK-01", "VO-96", "BUT-BI", "VO-96", "THUOC-K"]
so_luong = [12, 40, 25, 3, 7]

print("1) enumerate + zip: đánh số dòng từ 1")
for so_dong, (ma, sl) in enumerate(zip(ma_hang, so_luong, strict=True), start=1):
    print(f"   dòng {so_dong}: {ma:<8} x{sl}")

print("\n2) continue để bỏ qua, break để dừng sớm")
for ma, sl in zip(ma_hang, so_luong):
    if sl < 5:
        print(f"   bỏ qua {ma} (chỉ {sl} cái)")
        continue
    if ma.startswith("THUOC"):
        print(f"   gặp {ma}: dừng (thước kẻ tính ở báo cáo khác)")
        break
    print(f"   cộng {ma}")

print("\n3) for ... else: tìm mã trùng đầu tiên")


def tim_trung(danh_sach: list[str]) -> str | None:
    da_gap: set[str] = set()
    for ma in danh_sach:
        if ma in da_gap:
            print(f"   trùng: {ma}")
            break
        da_gap.add(ma)
    else:                       # chỉ chạy khi vòng lặp KHÔNG gặp break
        print("   không có mã trùng")
        return None
    return ma


tim_trung(ma_hang)
tim_trung(["A001", "A002", "A003"])

print("\n4) while: trả góp đến khi hết nợ")
con_no = Decimal("1250000")
thang = 0
while con_no > 0:
    thang += 1
    tra = min(con_no, Decimal("400000"))
    con_no -= tra
    print(f"   tháng {thang}: trả {tra:,} đ, còn {con_no:,} đ")

print("\n5) zip(strict=True) bắt lỗi hai danh sách lệch độ dài")
try:
    list(zip(["A001", "A002"], [45000], strict=True))
except ValueError as loi:
    print("   ValueError:", loi)
