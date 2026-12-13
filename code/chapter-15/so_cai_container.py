"""Giao thức container: __len__, __getitem__ (cả slice), __contains__, __iter__.

SoCai chỉ cần __len__ + __getitem__ là đủ để Python cho for, in, reversed hoạt động;
kế thừa collections.abc.Sequence thì có thêm index(), count() miễn phí.
"""
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GiaoDich:
    ma: str
    so_tien: int


class SoCaiToiGian:
    """Chỉ có __getitem__ — giao thức tuần tự kiểu "cũ" vẫn còn chạy."""
    def __init__(self, dong: list[GiaoDich]) -> None:
        self._dong = dong

    def __getitem__(self, i: int) -> GiaoDich:
        return self._dong[i]          # IndexError ở cuối sẽ dừng vòng for


class SoCai(Sequence[GiaoDich]):
    def __init__(self, dong: list[GiaoDich]) -> None:
        self._dong = list(dong)
        self._theo_ma = {g.ma: g for g in self._dong}  # cho __contains__ O(1)

    def __len__(self) -> int:
        return len(self._dong)

    def __getitem__(self, i):
        if isinstance(i, slice):
            return SoCai(self._dong[i])  # cắt lát trả về SoCai, không phải list
        return self._dong[i]

    def __contains__(self, x: object) -> bool:
        ma = x.ma if isinstance(x, GiaoDich) else x
        return ma in self._theo_ma

    def __repr__(self) -> str:
        return f"SoCai({len(self)} giao dịch)"


du_lieu = [GiaoDich("A001", 45000), GiaoDich("A002", 25000), GiaoDich("A003", 30000)]

cu = SoCaiToiGian(du_lieu)
print("1. for trên lớp chỉ có __getitem__:", [g.ma for g in cu])
print("   'in' cũng chạy (quét tuần tự):", du_lieu[1] in cu)

sc = SoCai(du_lieu)
print("2.", sc, "| len =", len(sc), "| sc[-1] =", sc[-1].ma)
print("3. slice:", sc[1:], "| reversed:", [g.ma for g in reversed(sc)])
print("4. 'A002' in sc:", "A002" in sc, "| 'Z999' in sc:", "Z999" in sc)
print("5. mixin miễn phí: index =", sc.index(du_lieu[2]), "| count =", sc.count(du_lieu[0]))
print("6. tổng:", sum(g.so_tien for g in sc))
print("7. thiếu phương thức trừu tượng -> không tạo được:")


class SoCaiThieu(Sequence):
    def __len__(self) -> int:
        return 0


try:
    SoCaiThieu()
except TypeError as e:
    print("  ", e)
