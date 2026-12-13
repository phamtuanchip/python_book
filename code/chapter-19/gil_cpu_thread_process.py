"""Việc nặng CPU: thread vs process vs interpreter con, trên bản có GIL.

In tỉ lệ đã làm tròn về mức thô để output ổn định giữa các lần chạy.
"""
import os
import sys
import time
from concurrent.futures import (InterpreterPoolExecutor, ProcessPoolExecutor,
                                ThreadPoolExecutor)

from _tai_cpu import tinh_checksum

SO_VIEC = 8
SO_WORKER = 4


def do(ham) -> float:
    t0 = time.perf_counter()
    ham()
    return time.perf_counter() - t0


def xep_muc(ti_le: float) -> str:
    # Ngưỡng thô 1,5 lần: máy đang bận việc khác vẫn cho cùng kết luận.
    if ti_le < 1.5:
        return "không nhanh hơn đáng kể (dưới 1,5 lần)"
    return "nhanh hơn rõ rệt (từ 1,5 lần trở lên)"


def chay_pool(Lop) -> list[int]:
    with Lop(max_workers=SO_WORKER) as pool:
        return list(pool.map(tinh_checksum, range(SO_VIEC)))


if __name__ == "__main__":     # bắt buộc với process trên Windows (spawn)
    gil = getattr(sys, "_is_gil_enabled", lambda: True)()
    print("GIL đang bật:", gil)
    du_cpu = (os.cpu_count() or 1) >= SO_WORKER
    chuan = [tinh_checksum(i) for i in range(SO_VIEC)]
    t_tuan_tu = min(do(lambda: [tinh_checksum(i) for i in range(SO_VIEC)]) for _ in range(2))
    for ten, Lop in [("ThreadPoolExecutor", ThreadPoolExecutor),
                     ("ProcessPoolExecutor", ProcessPoolExecutor),
                     ("InterpreterPoolExecutor", InterpreterPoolExecutor)]:
        assert chay_pool(Lop) == chuan        # cùng kết quả
        t = min(do(lambda: chay_pool(Lop)) for _ in range(2))
        ti_le = t_tuan_tu / t
        print(f"{ten:<24}: {xep_muc(ti_le) if du_cpu else 'máy ít lõi, bỏ qua so sánh'}")
