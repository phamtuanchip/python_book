"""Generic với cú pháp PEP 695 (từ Python 3.12): class Kho[T], def f[T], type X = ...

Phần cuối soi bên trong: TypeVar được tạo ra sao, alias đánh giá lười.
"""
from collections.abc import Callable, Iterable
from decimal import Decimal


class Kho[T]:
    """Một kho chứa phần tử cùng kiểu T (ví dụ: GiaoDich, CuaHang...)."""

    def __init__(self) -> None:
        self._items: list[T] = []

    def them(self, item: T) -> None:
        self._items.append(item)

    def loc(self, dieu_kien: Callable[[T], bool]) -> list[T]:
        return [x for x in self._items if dieu_kien(x)]


def dau_tien[T](xs: Iterable[T], mac_dinh: T) -> T:
    return next(iter(xs), mac_dinh)


# T bị chặn trên (bound): chỉ nhận kiểu "cộng được như tiền".
def tong_tien[N: (int, Decimal)](xs: Iterable[N], khoi_dau: N) -> N:
    tong = khoi_dau
    for x in xs:
        tong += x
    return tong


type MaCuaHang = int
type TheoCuaHang[V] = dict[MaCuaHang, list[V]]   # alias có tham số
type ChuaDinhNghia = LopSeDinhNghiaSau          # tên chưa tồn tại: vẫn hợp lệ!

kho: Kho[int] = Kho()
for so in (45000, 25000, 30000):
    kho.them(so)
print("1. loc > 26000:", kho.loc(lambda x: x > 26000))
print("2. dau_tien:", dau_tien([], mac_dinh="(trống)"), dau_tien("ABC", ""))
print("3. tong_tien:", tong_tien([Decimal("0.1"), Decimal("0.2")], Decimal(0)))

print("== Bên trong ==")
(T,) = Kho.__type_params__
print("Kho.__type_params__:", Kho.__type_params__, "| kiểu:", type(T).__name__)
print("Kho bases ngầm:", [b.__name__ for b in Kho.__mro__])
print("Kho[int]:", Kho[int], "| __origin__ is Kho:", Kho[int].__origin__ is Kho)
(N,) = tong_tien.__type_params__
print("N.__constraints__:", N.__constraints__)
print("T.__infer_variance__:", T.__infer_variance__)
print("TheoCuaHang:", type(TheoCuaHang).__name__, "| giá trị:", TheoCuaHang.__value__)
print("TheoCuaHang[str]:", TheoCuaHang[str])
try:
    ChuaDinhNghia.__value__
except NameError as e:
    print("ChuaDinhNghia.__value__ ->", e)


class LopSeDinhNghiaSau: ...


print("sau khi định nghĩa lớp:", ChuaDinhNghia.__value__.__name__)
