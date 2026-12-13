"""Vector hóa bằng numpy: cộng doanh thu theo (cửa hàng, ngày) cho 1 triệu giao dịch.
Vòng lặp Python xử lý từng đối tượng int; numpy chạy một vòng lặp C trên mảng int64 liền nhau."""
from __future__ import annotations

import time
from collections import defaultdict

import numpy as np

from _bao_cao_hoa_mai import bao_cao_numpy

N = 1_000_000
rng = np.random.default_rng(2026)
CH = rng.integers(1, 39, N)                 # cửa hàng 1..38
NGAY = rng.integers(1, 31, N)               # ngày 1..30 tháng 9
TIEN = rng.integers(1, 6, N) * rng.integers(6, 46, N) * 500   # số lượng x đơn giá (VND)


def bang_vong_lap(ch: list[int], ngay: list[int], tien: list[int]) -> dict[tuple[int, str], int]:
    kq: dict[tuple[int, str], int] = defaultdict(int)
    for c, n, t in zip(ch, ngay, tien):
        kq[(c, f"2026-09-{n:02d}")] += t
    return dict(kq)


def bam_gio(fn, *args):
    t0 = time.perf_counter()
    kq = fn(*args)
    return kq, time.perf_counter() - t0


if __name__ == "__main__":
    ds = (CH.tolist(), NGAY.tolist(), TIEN.tolist())     # dữ liệu dạng list Python
    kq_py, t_py = bam_gio(bang_vong_lap, *ds)
    kq_np, t_np = bam_gio(bao_cao_numpy, CH, NGAY, TIEN)
    print("Số nhóm (cửa hàng, ngày):", len(kq_np))
    print("Hai cách cho cùng kết quả:", kq_py == kq_np)
    print("Tổng doanh thu tháng 9:", f"{int(TIEN.sum()):,} đ")
    print("numpy nhanh hơn vòng lặp ít nhất 10 lần:", t_py / t_np >= 10)

    # Lọc kiểu vector: mặt nạ boolean thay cho if trong vòng lặp
    mat_na = (CH == 17) & (NGAY >= 25)
    print("CH17 từ 25/9:", int(mat_na.sum()), "giao dịch,", f"{int(TIEN[mat_na].sum()):,} đ")

    # Bẫy: dtype nhỏ tràn số âm thầm, Python int thì không bao giờ tràn
    nho = TIEN[:5].astype(np.int16)
    print("Ép về int16 (tràn số):", nho.tolist(), "so với gốc", TIEN[:5].tolist())
