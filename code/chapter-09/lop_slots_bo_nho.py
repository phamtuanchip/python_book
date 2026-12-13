"""Góc chuyên sâu: một đối tượng Python tốn bao nhiêu bộ nhớ, và vì sao.

So sánh 200.000 giao dịch biểu diễn bằng: dict, class thường,
class có __slots__, dataclass(slots=True) và tuple. Đo bằng tracemalloc
(chỉ tính phần cấp phát mới), in tỉ lệ làm tròn để output tất định.
"""
import sys
import tracemalloc
from dataclasses import dataclass

N = 200_000


class Thuong:
    def __init__(self, ma, ngay, so_tien):
        self.ma = ma
        self.ngay = ngay
        self.so_tien = so_tien


class CoSlots:
    __slots__ = ("ma", "ngay", "so_tien")

    def __init__(self, ma, ngay, so_tien):
        self.ma = ma
        self.ngay = ngay
        self.so_tien = so_tien


@dataclass(slots=True)
class DcSlots:
    ma: str
    ngay: str
    so_tien: int


# Dùng chung một chuỗi và một số cho mọi bản ghi để chỉ đo "vỏ" đối tượng.
MA, NGAY, TIEN = "A001", "2026-12-01", 45_000

cach_tao = {
    "dict": lambda: {"ma": MA, "ngay": NGAY, "so_tien": TIEN},
    "class thường": lambda: Thuong(MA, NGAY, TIEN),
    "class __slots__": lambda: CoSlots(MA, NGAY, TIEN),
    "dataclass slots": lambda: DcSlots(MA, NGAY, TIEN),
    "tuple": lambda: (MA, NGAY, TIEN),
}


def do(tao) -> int:
    tracemalloc.start()
    ds = [tao() for _ in range(N)]
    dung, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del ds
    return dung


ket_qua = {ten: do(tao) for ten, tao in cach_tao.items()}
goc = ket_qua["class __slots__"]
print(f"{'cách biểu diễn':<16} {'byte/bản ghi':>13} {'so với slots':>13}")
for ten, b in ket_qua.items():
    print(f"{ten:<16} {round(b / N, -1):>13.0f} {b / goc:>12.1f}x")

# sys.getsizeof chỉ đo "vỏ", không đo thứ được trỏ tới
t, s = Thuong(MA, NGAY, TIEN), CoSlots(MA, NGAY, TIEN)
print("getsizeof Thuong:", sys.getsizeof(t), "| CoSlots:", sys.getsizeof(s))
print("CoSlots.ma là:", type(CoSlots.__dict__["ma"]).__name__)
try:
    s.ghi_chu = "x"
except AttributeError as exc:
    print("AttributeError:", exc)
# Hỏi tới __dict__ của đối tượng thường sẽ buộc CPython "vật chất hóa" dict
print("dict thuộc tính khi bị hỏi tới:", sys.getsizeof(vars(t)), "byte")
