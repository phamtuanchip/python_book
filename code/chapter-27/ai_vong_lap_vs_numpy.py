"""Cùng một phép tính, hai cách viết: vòng lặp Python thuần và numpy.

Ví dụ minh họa vì sao Python "điều phối" còn phần tính nặng nằm trong mã C:
tích vô hướng 1 triệu phần tử. Kết quả giống nhau (trong sai số dấu phẩy động),
còn thời gian khác nhau nhiều lần. Chỉ in kết luận dạng tất định, không in số giây.
"""
import time

import numpy as np

N = 1_000_000
rng = np.random.default_rng(seed=27)
a = rng.random(N)
b = rng.random(N)

# Bản Python thuần cần list float thật sự (mỗi phần tử là một PyFloatObject).
a_list = a.tolist()
b_list = b.tolist()


def dot_python(xs: list[float], ys: list[float]) -> float:
    """Tích vô hướng bằng vòng lặp: mỗi bước là vài lệnh bytecode."""
    total = 0.0
    for x, y in zip(xs, ys):
        total += x * y
    return total


def do_thoi_gian(ham, *args, lap: int = 3) -> float:
    """Lấy thời gian nhỏ nhất trong vài lần chạy (giảm nhiễu)."""
    best = float("inf")
    for _ in range(lap):
        t0 = time.perf_counter()
        ham(*args)
        best = min(best, time.perf_counter() - t0)
    return best


ket_qua_py = dot_python(a_list, b_list)
ket_qua_np = float(a @ b)  # toán tử @ có từ Python 3.5 (PEP 465)

print(f"Python thuần : {ket_qua_py:,.3f}")
print(f"numpy (a @ b): {ket_qua_np:,.3f}")
print("Hai kết quả gần bằng nhau:", abs(ket_qua_py - ket_qua_np) < 1e-6 * ket_qua_np)

t_py = do_thoi_gian(dot_python, a_list, b_list)
t_np = do_thoi_gian(np.dot, a, b)
ti_le = t_py / t_np
print("numpy nhanh hơn ít nhất 20 lần:", ti_le >= 20)
