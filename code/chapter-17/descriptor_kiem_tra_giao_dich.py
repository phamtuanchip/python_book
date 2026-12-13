"""Descriptor với __set_name__: một chỗ kiểm tra dữ liệu, dùng cho mọi trường.

Lớp GiaoDich khai báo trường giống dataclass, nhưng mọi phép gán
(kể cả sau khi tạo đối tượng) đều đi qua __set__ của descriptor.
"""
from decimal import Decimal

from _truong_du_lieu import ChuoiKhongRong, SoLuong, SoTienVND


class GiaoDich:
    ma = ChuoiKhongRong()
    don_gia = SoTienVND()
    so_luong = SoLuong()

    def __init__(self, ma: str, don_gia: int | str, so_luong: int) -> None:
        self.ma = ma
        self.don_gia = don_gia
        self.so_luong = so_luong

    @property
    def thanh_tien(self) -> Decimal:
        return self.don_gia * self.so_luong


gd = GiaoDich(" A001 ", "15000", 3)
print("mã:", repr(gd.ma), "| thành tiền:", gd.thanh_tien)
print("__dict__ của instance:", gd.__dict__)
print("truy cập qua lớp:", type(GiaoDich.don_gia).__name__, "tên =", GiaoDich.don_gia.ten)

# Ba dòng dữ liệu bẩn kiểu file cửa hàng số 17.
for dong in [("A002", 25000.0, 1), ("A003", "-30000", 1), ("", "1000", 1)]:
    try:
        GiaoDich(*dong)
    except (TypeError, ValueError) as e:
        print("từ chối:", e)

# Gán sau khi tạo cũng bị kiểm tra: descriptor dữ liệu thắng __dict__.
try:
    gd.so_luong = 0
except ValueError as e:
    print("gán lại bị chặn:", e)
gd.__dict__["so_luong"] = 99          # ghi lén vào __dict__ với đúng tên trường
print("sau khi ghi lén, gd.so_luong =", gd.so_luong)
