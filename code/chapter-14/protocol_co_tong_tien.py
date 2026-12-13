"""Protocol (PEP 544): kiểu theo cấu trúc — "có phương thức tong_tien() là được".

Không cần kế thừa. runtime_checkable cho phép isinstance(), nhưng chỉ kiểm
sự tồn tại của tên phương thức, không kiểm chữ ký hay kiểu trả về.
"""
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@runtime_checkable
class CoTongTien(Protocol):
    def tong_tien(self) -> int: ...


@dataclass
class HoaDon:
    dong: list[int]

    def tong_tien(self) -> int:
        return sum(self.dong)


@dataclass
class PhieuTraHang:
    so_tien: int

    def tong_tien(self) -> int:
        return -self.so_tien


class GiaMao:
    tong_tien = "tôi không phải phương thức"  # chỉ có cái tên


def tong_so_cai(cac_chung_tu: list[CoTongTien]) -> int:
    return sum(c.tong_tien() for c in cac_chung_tu)


chung_tu = [HoaDon([45000, 25000]), PhieuTraHang(5000)]
print("1. tổng sổ cái:", tong_so_cai(chung_tu))
print("2. HoaDon có kế thừa CoTongTien?", CoTongTien in HoaDon.__mro__)
print("3. isinstance(HoaDon(...), CoTongTien):", isinstance(chung_tu[0], CoTongTien))
print("4. isinstance(GiaMao(), CoTongTien):", isinstance(GiaMao(), CoTongTien))
print("5. isinstance(42, CoTongTien):", isinstance(42, CoTongTien))
print("6. thành viên protocol:", sorted(CoTongTien.__protocol_attrs__))
try:
    tong_so_cai([GiaMao()])
except TypeError as e:
    print("7. GiaMao lọt qua isinstance nhưng vỡ khi gọi:", e)
