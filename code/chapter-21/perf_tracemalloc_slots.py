"""Đo bộ nhớ bằng tracemalloc: cùng 100.000 giao dịch, sáu cách biểu diễn khác nhau.
__slots__ bỏ __dict__ của từng đối tượng; mảng numpy bỏ luôn đối tượng Python cho từng số."""
from __future__ import annotations

import linecache
import tracemalloc
from dataclasses import dataclass

import numpy as np

N = 100_000


class GiaoDich:
    def __init__(self, ch: int, ngay: int, tien: int) -> None:
        self.ch, self.ngay, self.tien = ch, ngay, tien


class GiaoDichSlots:
    __slots__ = ("ch", "ngay", "tien")

    def __init__(self, ch: int, ngay: int, tien: int) -> None:
        self.ch, self.ngay, self.tien = ch, ngay, tien


@dataclass(slots=True, frozen=True)
class GiaoDichDC:
    ch: int
    ngay: int
    tien: int


def tien(i: int) -> int:
    return 100_000 + i * 7          # số lớn > 256: mỗi giá trị là một đối tượng int riêng


CACH = {
    "dict": lambda: [{"ch": i % 38 + 1, "ngay": i % 30 + 1, "tien": tien(i)} for i in range(N)],
    "class thường": lambda: [GiaoDich(i % 38 + 1, i % 30 + 1, tien(i)) for i in range(N)],
    "class (chạm __dict__)": lambda: [g for i in range(N)
                                    if (g := GiaoDich(i % 38 + 1, i % 30 + 1, tien(i))).__dict__],
    "class __slots__": lambda: [GiaoDichSlots(i % 38 + 1, i % 30 + 1, tien(i)) for i in range(N)],
    "dataclass(slots)": lambda: [GiaoDichDC(i % 38 + 1, i % 30 + 1, tien(i)) for i in range(N)],
    "tuple": lambda: [(i % 38 + 1, i % 30 + 1, tien(i)) for i in range(N)],
    "3 cột numpy": lambda: (np.arange(N, dtype=np.int8) % 38 + 1,
                            np.arange(N, dtype=np.int8) % 30 + 1,
                            100_000 + np.arange(N, dtype=np.int64) * 7),
}


def do_bo_nho(tao) -> tuple[int, object]:
    tracemalloc.start()
    obj = tao()
    hien_tai, _dinh = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return hien_tai, obj


if __name__ == "__main__":
    ket_qua = {}
    for ten, tao in CACH.items():
        byte, obj = do_bo_nho(tao)
        ket_qua[ten] = byte / N
        del obj
    for ten, b in ket_qua.items():
        print(f"{ten:<22} ~{round(b / 4) * 4:>4} byte/giao dịch")   # làm tròn bội 4
    print("__slots__ tiết kiệm ít nhất 20% so với class thường:",
          ket_qua["class __slots__"] < 0.8 * ket_qua["class thường"])
    print("Chạm vào __dict__ làm class thường phình ra ít nhất 1,3 lần:",
          ket_qua["class (chạm __dict__)"] > 1.3 * ket_qua["class thường"])
    print("numpy nhỏ hơn dict ít nhất 15 lần:", ket_qua["dict"] / ket_qua["3 cột numpy"] >= 15)
    print("Đối tượng __slots__ không có __dict__:", not hasattr(GiaoDichSlots(1, 1, 1), "__dict__"))

    # Tìm DÒNG cấp phát nhiều nhất bằng snapshot
    tracemalloc.start()
    giu = CACH["dict"]()
    top = tracemalloc.take_snapshot().statistics("lineno")[0]
    tracemalloc.stop()
    print("Dòng cấp phát nhiều nhất khi tạo bản dict: dòng", top.traceback[0].lineno,
          "->", linecache.getline(__file__, top.traceback[0].lineno).strip()[:40])
