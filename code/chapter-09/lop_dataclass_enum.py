"""dataclass và enum: viết ít hơn, sai ít hơn.

Minh họa: @dataclass(frozen=True, slots=True), __post_init__ để kiểm tra,
field(default_factory=...), so sánh/sắp xếp, replace(), StrEnum cho
nhóm hàng, và match theo cấu trúc trên dataclass.
"""
from dataclasses import dataclass, field, replace, asdict, FrozenInstanceError
from datetime import date
from enum import StrEnum


class NhomHang(StrEnum):
    SACH = "Sách"
    VO_BUT = "Vở, bút"
    KHAC = "Khác"


@dataclass(frozen=True, slots=True, order=True)
class GiaoDich:
    ngay: date
    ma: str
    nhom: NhomHang = field(compare=False)
    so_tien: int = field(compare=False)

    def __post_init__(self) -> None:
        if self.so_tien < 0:
            raise ValueError(f"{self.ma}: số tiền âm")


@dataclass
class BaoCaoThang:
    thang: str
    giao_dich: list[GiaoDich] = field(default_factory=list)  # mỗi báo cáo một list riêng

    @property
    def tong(self) -> int:
        return sum(g.so_tien for g in self.giao_dich)


ds = [
    GiaoDich(date(2027, 1, 1), "A003", NhomHang("Sách"), 30_000),
    GiaoDich(date(2026, 12, 2), "A002", NhomHang.VO_BUT, 25_000),
    GiaoDich(date(2026, 12, 1), "A001", NhomHang.SACH, 45_000),
]
print(ds[2])
print("sắp xếp theo (ngay, ma):", [g.ma for g in sorted(ds)])

bc = BaoCaoThang("2026-12", [g for g in ds if g.ngay.month == 12])
print(f"{bc.thang}: {len(bc.giao_dich)} giao dịch, tổng {bc.tong:_} VND")
print("hai báo cáo rỗng dùng chung list?", BaoCaoThang("x").giao_dich is BaoCaoThang("y").giao_dich)

try:
    ds[0].so_tien = 0
except FrozenInstanceError as exc:
    print("FrozenInstanceError:", exc)
sua = replace(ds[0], so_tien=31_000)  # tạo bản mới thay vì sửa tại chỗ
print("bản sửa:", sua.so_tien, "| bản gốc:", ds[0].so_tien)
print("asdict:", asdict(ds[1]))

# Enum: so sánh bằng danh tính, có kiểm tra giá trị hợp lệ
print(NhomHang.SACH == "Sách", NhomHang.SACH is NhomHang("Sách"))
try:
    NhomHang("Sach")  # thiếu dấu
except ValueError as exc:
    print("ValueError:", exc)

for g in ds:
    match g:
        case GiaoDich(nhom=NhomHang.SACH, so_tien=t) if t >= 40_000:
            print(g.ma, "-> sách giá trị lớn")
        case GiaoDich(nhom=NhomHang.SACH):
            print(g.ma, "-> sách")
        case _:
            print(g.ma, "-> nhóm khác")
print("có __dict__?", hasattr(ds[0], "__dict__"), "| __slots__ =", GiaoDich.__slots__)
