"""Góc chuyên sâu: bên trong một hàm CPython.

- def tạo đối tượng function bọc một code object (__code__).
- Trình biên dịch quyết định phạm vi lúc biên dịch: LOAD_FAST / LOAD_GLOBAL / LOAD_DEREF.
- Chi phí một lời gọi hàm và chi phí tra tên global, đo bằng timeit (in theo bậc).
"""
import dis
import sys
import timeit

VAT = 0.08


def ngoai(he_so: int):
    phi = 15_000

    def trong(tien: int) -> float:
        tam = tien * he_so + phi
        return round(tam * VAT)

    return trong


f = ngoai(2)
co = f.__code__
print("1) Giải phẫu hàm 'trong':")
print("   co_varnames (cục bộ):", co.co_varnames)
print("   co_freevars (từ hàm bao):", co.co_freevars)
print("   co_names (global/thuộc tính):", co.co_names)
print("   co_argcount:", co.co_argcount, "| ngoai.__code__.co_cellvars:", ngoai.__code__.co_cellvars)

print("\n2) Lệnh nạp tên trong bytecode của 'trong':")
for ins in dis.get_instructions(f):
    if ins.opname.startswith(("LOAD_FAST", "LOAD_GLOBAL", "LOAD_DEREF", "STORE_FAST")):
        print(f"   {ins.opname:<22} {ins.argrepr}")


def cong_truc_tiep(n: int) -> int:
    s = 0
    for i in range(n):
        s += i
    return s


def cong(a: int, b: int) -> int:
    return a + b


def cong_qua_ham(n: int) -> int:
    s = 0
    for i in range(n):
        s = cong(s, i)
    return s


def do(ham) -> float:
    return min(timeit.repeat(lambda: ham(10_000), number=100, repeat=7))


print("\n3) Đo trên máy tác giả (min của 7 lần):")
r = do(cong_qua_ham) / do(cong_truc_tiep)
nhan = "chậm hơn từ 1,5 lần trở lên" if r >= 1.5 else "chênh lệch nhỏ"
print("   vòng lặp gọi hàm cong() mỗi bước so với cộng tại chỗ:", nhan)

print("\n4) Đệ quy: mỗi lời gọi Python tốn một frame; có giới hạn độ sâu")


def dem_nguoc(n: int) -> int:
    return 0 if n == 0 else 1 + dem_nguoc(n - 1)


print("   sys.getrecursionlimit() =", sys.getrecursionlimit())
print("   dem_nguoc(500) =", dem_nguoc(500))
try:
    dem_nguoc(100_000)
except RecursionError as loi:
    print("   dem_nguoc(100_000) -> RecursionError:", str(loi)[:40] + "...")
