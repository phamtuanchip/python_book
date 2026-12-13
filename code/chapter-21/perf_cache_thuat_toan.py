"""Thuật toán thắng vi tối ưu: O(n²) so với O(n) khi dữ liệu tăng 4 lần, và functools.cache
cho hàm thuần được gọi lặp lại với ít đầu vào khác nhau."""
from __future__ import annotations

import time
from datetime import datetime
from functools import cache

from _bao_cao_hoa_mai import sinh_du_lieu


def trung_bang_list(ma: list[str]) -> int:
    da_thay: list[str] = []
    trung = 0
    for m in ma:
        if m in da_thay:
            trung += 1
        else:
            da_thay.append(m)
    return trung


def trung_bang_set(ma: list[str]) -> int:
    return len(ma) - len(set(ma))


def bam_gio(fn, arg, lap: int = 3) -> tuple[int, float]:
    """Chạy vài lần, lấy thời gian nhỏ nhất (bớt nhiễu)."""
    tot = float("inf")
    for _ in range(lap):
        t0 = time.perf_counter()
        kq = fn(arg)
        tot = min(tot, time.perf_counter() - t0)
    return kq, tot


@cache
def doc_ngay(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%d")


if __name__ == "__main__":
    nho = [d.split(",", 1)[0] for d in sinh_du_lieu(3_000)]
    lon = [d.split(",", 1)[0] for d in sinh_du_lieu(12_000)]
    for ten, fn in (("list (O(n²))", trung_bang_list), ("set  (O(n)) ", trung_bang_set)):
        k1, t1 = bam_gio(fn, nho)
        k2, t2 = bam_gio(fn, lon)
        # 4 lần dữ liệu: O(n) -> ~4 lần thời gian, O(n²) -> ~16 lần
        print(f"{ten}: {k1} và {k2} dòng trùng; thời gian tăng hơn 8 lần: {t2 / t1 > 8}")

    ngay = [d.split(",")[2] for d in sinh_du_lieu(50_000)]
    t0 = time.perf_counter(); [datetime.strptime(s, "%Y-%m-%d") for s in ngay]
    t_khong = time.perf_counter() - t0
    t0 = time.perf_counter(); [doc_ngay(s) for s in ngay]
    t_co = time.perf_counter() - t0
    print("cache_info:", doc_ngay.cache_info())
    print("Có cache nhanh hơn ít nhất 5 lần:", t_khong / t_co >= 5)
