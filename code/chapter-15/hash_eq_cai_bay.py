"""Cái bẫy __eq__/__hash__: định nghĩa __eq__ làm mất __hash__; hash thay đổi làm "mất" khóa."""
from dataclasses import dataclass


class MatHang:
    def __init__(self, ma: str) -> None:
        self.ma = ma

    def __eq__(self, other: object) -> bool:
        return isinstance(other, MatHang) and self.ma == other.ma


print("1. MatHang.__hash__ =", MatHang.__hash__)
try:
    {MatHang("VO-01")}
except TypeError as e:
    print("   đưa vào set ->", e)


class MatHangSua:
    """Có __hash__ nhưng dựa trên thuộc tính SỬA ĐƯỢC — sai lầm thầm lặng."""
    def __init__(self, ma: str) -> None:
        self.ma = ma

    def __eq__(self, other: object) -> bool:
        return isinstance(other, MatHangSua) and self.ma == other.ma

    def __hash__(self) -> int:
        return hash(self.ma)


but = MatHangSua("BUT-01")
ton_kho = {but: 120}
but.ma = "BUT-02"                     # đổi khóa sau khi đã vào dict
print("2. but in ton_kho:", but in ton_kho)
print("   MatHangSua('BUT-01') in ton_kho:", MatHangSua("BUT-01") in ton_kho)
print("   nhưng dict vẫn có", len(ton_kho), "phần tử — một khóa 'ma' không tìm lại được")


@dataclass(frozen=True)
class MaHang:
    ma: str
    nhom: str


print("3. dataclass(frozen=True) tự sinh __hash__:", hash(MaHang("A", "Sách")) ==
      hash(MaHang("A", "Sách")))


@dataclass
class MaHangMo:
    ma: str


print("4. dataclass thường (eq=True, frozen=False): __hash__ =", MaHangMo.__hash__)
print("5. hash(-1) == hash(-2):", hash(-1) == hash(-2), "(-1 dành cho báo lỗi ở tầng C)")
print("6. hash(1) == hash(1.0) == hash(True):", hash(1) == hash(1.0) == hash(True),
      "-> {1, 1.0, True} có", len({1, 1.0, True}), "phần tử")
