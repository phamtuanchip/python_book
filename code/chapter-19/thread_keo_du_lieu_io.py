"""Thread cho I/O chặn: kéo dữ liệu 38 cửa hàng Hoa Mai song song.

Mạng được mô phỏng bằng time.sleep (hàm chặn, nhả GIL trong lúc chờ).
"""
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

SO_CUA_HANG = 38
DO_TRE = 0.05  # giây mỗi lần gọi "API" của một cửa hàng


def keo_du_lieu(ma: int) -> tuple[int, int]:
    time.sleep(DO_TRE)                      # chờ mạng: GIL được nhả ra
    return ma, 1000 * ma                    # (mã cửa hàng, số dòng giả lập)


t0 = time.perf_counter()
tuan_tu = [keo_du_lieu(m) for m in range(1, SO_CUA_HANG + 1)]
t_tuan_tu = time.perf_counter() - t0

t0 = time.perf_counter()
ket_qua: dict[int, int] = {}
ten_thread: set[str] = set()
with ThreadPoolExecutor(max_workers=8, thread_name_prefix="keo") as pool:
    tuong_lai = {pool.submit(keo_du_lieu, m): m for m in range(1, SO_CUA_HANG + 1)}
    for fut in as_completed(tuong_lai):     # nhận theo thứ tự xong, không theo thứ tự gửi
        ma, so_dong = fut.result()
        ket_qua[ma] = so_dong
t_thread = time.perf_counter() - t0

print("số cửa hàng:", len(ket_qua), "| tổng số dòng:", sum(ket_qua.values()))
print("kết quả giống tuần tự?", sorted(ket_qua.items()) == tuan_tu)
ti_le = t_tuan_tu / t_thread
# 38 việc, 8 thread -> lý thuyết tối đa ~38/5 = 7.6 lần.
muc = "nhanh hơn trên 4 lần" if ti_le > 4 else "nhanh hơn chưa tới 4 lần"
print(f"8 thread so với tuần tự: {muc}")
print("thread đang sống sau khi thoát with:", threading.active_count())
