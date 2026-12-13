"""Góc chuyên sâu: vì sao numpy nhanh và gọn hơn list — và nó trả giá bằng gì.

1) Bộ nhớ: list giữ con trỏ tới các đối tượng int riêng lẻ; ndarray giữ một khối byte liền.
2) Tốc độ: sum() đi từng PyObject; np.sum chạy vòng lặp C trên khối liền (tỉ lệ, máy tác giả).
3) Cái giá: int64 có thể tràn âm thầm; cách cộng float khác nhau cho kết quả khác nhau.
"""
import math
import sys
import timeit

import numpy as np

N = 1_000_000
values = list(range(10_000_000, 10_000_000 + N))  # số tiền giả, mỗi số là một PyLong riêng
arr = np.array(values, dtype=np.int64)

list_shell = sys.getsizeof(values)
int_objects = sum(sys.getsizeof(v) for v in values)
print(f"list: vỏ {list_shell / 1e6:.1f} MB + {N} đối tượng int {int_objects / 1e6:.1f} MB")
print(f"ndarray int64: {arr.nbytes / 1e6:.1f} MB dữ liệu, {sys.getsizeof(arr) - arr.nbytes} byte đầu đề")
print("Mỗi int Python:", sys.getsizeof(values[0]), "byte; mỗi phần tử int64:", arr.itemsize, "byte")

t_list = min(timeit.repeat(lambda: sum(values), number=5, repeat=3))
t_np = min(timeit.repeat(lambda: arr.sum(), number=5, repeat=3))
print("Cùng kết quả:", sum(values) == int(arr.sum()))
print(f"np.sum nhanh hơn sum(list) ít nhất 5 lần: {t_list / t_np >= 5}")

# Tràn số: int Python không giới hạn, int64 thì quay vòng mà không báo lỗi khi cộng mảng.
big = np.array([2**62, 2**62], dtype=np.int64)
print("Tổng int64 của [2^62, 2^62]:", int(big.sum()), "| Python:", 2**62 + 2**62)

# Cộng float: thứ tự cộng thay đổi sai số làm tròn.
tenths = [0.1] * 1_000_000
naive = 0.0
for x in tenths:
    naive += x  # cộng dồn ngây thơ: sai số tích lũy
print("vòng lặp += :", repr(naive))
print("sum()      :", repr(sum(tenths)), "(từ 3.12 dùng tổng bù Neumaier)")
print("np.sum     :", repr(float(np.sum(np.array(tenths)))), "(cộng theo cặp — pairwise)")
print("math.fsum  :", repr(math.fsum(tenths)), "(chính xác tới làm tròn cuối)")
