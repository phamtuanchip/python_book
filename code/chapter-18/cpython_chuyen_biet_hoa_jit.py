"""Interpreter chuyên biệt hóa (PEP 659) và phát hiện JIT (PEP 744).

Chạy nóng một hàm, rồi xem dis(adaptive=True) thay opcode chung bằng opcode
chuyên biệt theo kiểu dữ liệu thật đã gặp.
"""
import dis
import io
import sys


def cong(a, b):
    return a + b


def opcode_cong(ham) -> list[str]:
    buf = io.StringIO()
    dis.dis(ham, adaptive=True, file=buf)
    return [dong.split()[0] for dong in buf.getvalue().splitlines()
            if dong.strip() and dong.split()[0].isupper() and "BINARY_OP" in dong]


print("trước khi chạy       :", opcode_cong(cong))
for _ in range(1000):
    cong(45_000, 25_000)
print("sau 1000 lần với int :", opcode_cong(cong))

def cong_chuoi(a, b):
    return a + b

for _ in range(1000):
    cong_chuoi("Hoa ", "Mai")
print("hàm khác, với str    :", opcode_cong(cong_chuoi))

def cong_tien(a, b):
    return a + b

for _ in range(1000):
    cong_tien(0.1, 0.2)
print("hàm khác, với float  :", opcode_cong(cong_tien))

# Đổi kiểu đột ngột: lệnh chuyên biệt "trượt" (deopt) rồi dần chuyên biệt lại.
for _ in range(1000):
    cong("A", "B")
print("cong() đổi sang str  :", opcode_cong(cong))

# JIT: chỉ có khi CPython được build với --enable-experimental-jit.
jit = getattr(sys, "_jit", None)
if jit is None:
    print("JIT: bản build này không có module sys._jit")
else:
    print("JIT có trong bản build?", jit.is_available(), "| đang bật?", jit.is_enabled())
    if not jit.is_available():
        print("-> chạy bằng interpreter chuyên biệt hóa, không có JIT copy-and-patch")
