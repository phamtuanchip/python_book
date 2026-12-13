"""Python "chậm" là chậm ở đâu? So vòng lặp thuần Python với sum() và numpy.

Cộng 1.000.000 số nguyên theo ba cách. Số đo phụ thuộc máy nên ta chỉ in
tỉ lệ làm tròn so với cách nhanh nhất, kèm kiểm tra ba cách cho cùng kết quả.
"""
import timeit

import numpy as np

N = 1_000_000
values = list(range(N))
array = np.arange(N, dtype=np.int64)


def loop_sum() -> int:
    total = 0
    for v in values:
        total += v
    return total


def builtin_sum() -> int:
    return sum(values)


def numpy_sum() -> int:
    return int(array.sum())


assert loop_sum() == builtin_sum() == numpy_sum() == N * (N - 1) // 2

timings = {}
for fn in (loop_sum, builtin_sum, numpy_sum):
    # Lấy lần nhanh nhất trong 5 lượt để giảm nhiễu từ hệ điều hành.
    timings[fn.__name__] = min(timeit.repeat(fn, number=3, repeat=5))

fastest = min(timings.values())
print("Cùng kết quả:", N * (N - 1) // 2)
for name, t in sorted(timings.items(), key=lambda kv: kv[1]):
    ratio = t / fastest
    label = "nhanh nhất" if ratio < 1.5 else f"chậm hơn khoảng {ratio:.0f} lần"
    print(f"  {name:<12} {label}")
