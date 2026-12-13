"""Tự phát hiện bản build free-threaded (PEP 703/779) và đo khả năng mở rộng theo thread.

Trên bản thường: GIL bật, thread không tăng tốc việc CPU.
Trên python3.15t (GIL tắt): cùng file này cho thấy thread tăng tốc thật.
"""
import os
import sys
import sysconfig
import time
from concurrent.futures import ThreadPoolExecutor

from _tai_cpu import tinh_checksum

ban_build_ft = bool(sysconfig.get_config_var("Py_GIL_DISABLED"))
gil_bat = sys._is_gil_enabled()       # có từ Python 3.13
print("bản build free-threaded:", ban_build_ft)
print("GIL đang bật lúc chạy  :", gil_bat)
if ban_build_ft and gil_bat:
    print("(GIL bị bật lại: có module C chưa khai báo hỗ trợ, hoặc PYTHON_GIL=1)")


def do_voi(so_thread: int, so_viec: int = 8) -> float:
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=so_thread) as pool:
        list(pool.map(tinh_checksum, range(so_viec)))
    return time.perf_counter() - t0


t1 = min(do_voi(1) for _ in range(2))
t4 = min(do_voi(4) for _ in range(2))
ti_le = t1 / t4
if (os.cpu_count() or 1) < 4:
    print("máy ít hơn 4 lõi: bỏ qua so sánh")
elif ti_le < 1.5:
    print("4 thread so với 1 thread: không nhanh hơn đáng kể -> GIL tuần tự hóa bytecode")
else:
    print("4 thread so với 1 thread: nhanh hơn từ 1,5 lần trở lên -> các thread chạy song song thật")
