"""Lớp TienVND: một giá trị tiền "cư xử như kiểu có sẵn" nhờ các phương thức dunder.

__repr__/__str__/__format__, __eq__/__hash__, total_ordering, __add__/__radd__ để
sum() chạy được, __mul__ với số lượng, __bool__, và NotImplemented.
"""
from functools import total_ordering


@total_ordering
class TienVND:
    __slots__ = ("_dong",)

    def __init__(self, dong: int) -> None:
        if not isinstance(dong, int):
            raise TypeError("TienVND chỉ nhận số nguyên đồng")
        self._dong = dong

    # --- biểu diễn ---------------------------------------------------------
    def __repr__(self) -> str:                 # cho lập trình viên
        return f"TienVND({self._dong})"

    def __str__(self) -> str:                  # cho người dùng
        return f"{self._dong:,}".replace(",", ".") + " đ"

    def __format__(self, spec: str) -> str:    # cho f"{x:>12}"
        return format(str(self), spec)

    # --- so sánh và băm ----------------------------------------------------
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TienVND):
            return NotImplemented
        return self._dong == other._dong

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, TienVND):
            return NotImplemented
        return self._dong < other._dong

    def __hash__(self) -> int:                 # bằng nhau => cùng hash
        return hash(self._dong)

    # --- số học ------------------------------------------------------------
    def __add__(self, other: object) -> "TienVND":
        if isinstance(other, TienVND):
            return TienVND(self._dong + other._dong)
        return NotImplemented

    def __radd__(self, other: object) -> "TienVND":
        if other == 0:                         # sum() bắt đầu từ số 0
            return self
        return self.__add__(other)

    def __mul__(self, so_luong: object) -> "TienVND":
        if isinstance(so_luong, int):
            return TienVND(self._dong * so_luong)
        return NotImplemented

    __rmul__ = __mul__

    def __bool__(self) -> bool:
        return self._dong != 0


ds = [TienVND(45000), TienVND(25000), TienVND(30000)]
print("repr:", ds[0], "|", repr(ds[0]), "|", f"[{ds[1]:>12}]")
print("sum():", sum(ds), "| 3 * TienVND(12000) =", 3 * TienVND(12000))
print("max/sorted:", max(ds), [str(x) for x in sorted(ds)])
print("<= nhờ total_ordering:", TienVND(1) <= TienVND(1))
print("set loại trùng:", len({TienVND(45000), TienVND(45000), TienVND(1)}))
print("bool(TienVND(0)):", bool(TienVND(0)))
print("TienVND(5) == 5:", TienVND(5) == 5, "(NotImplemented -> Python thử phía kia -> False)")
try:
    TienVND(5) + 5
except TypeError as e:
    print("TienVND + int:", e)
try:
    TienVND(5) < 5
except TypeError as e:
    print("TienVND < int:", e)
