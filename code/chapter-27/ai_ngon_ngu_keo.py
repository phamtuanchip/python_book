"""Python là "ngôn ngữ keo": đo cái giá của đối tượng Python và cách numpy né nó.

- list float: mỗi phần tử là một con trỏ 8 byte trỏ tới PyFloatObject riêng.
- ndarray: một khối byte liền mạch + metadata (dtype, shape, strides).
- Buffer protocol (PEP 3118): nhiều thư viện nhìn chung một vùng nhớ, không sao chép.
- dis: `a @ b` chỉ là MỘT lệnh BINARY_OP; vòng lặp nằm trong mã C của numpy.
"""
import dis
import sys

import numpy as np

n = 1_000
xs = [float(i) for i in range(n)]
arr = np.arange(n, dtype=np.float64)

list_bytes = sys.getsizeof(xs) + sum(sys.getsizeof(v) for v in xs)
print(f"Một float Python       : {sys.getsizeof(1.5)} byte")
print(f"list 1.000 float (tổng): {list_bytes:,} byte")
print(f"ndarray 1.000 float64  : {arr.nbytes:,} byte dữ liệu")
print(f"Tỉ lệ list / ndarray   : ~{list_bytes / arr.nbytes:.1f} lần")

# Strides: bước nhảy (byte) để sang phần tử kế tiếp theo mỗi chiều.
m = np.arange(12, dtype=np.float64).reshape(3, 4)
print("shape", m.shape, "strides", m.strides)
mt = m.T  # chuyển vị không sao chép, chỉ đổi strides
print("shape", mt.shape, "strides", mt.strides, "| chung bộ nhớ:", np.shares_memory(m, mt))

# Buffer protocol: memoryview nhìn thẳng vào bộ nhớ của ndarray.
mv = memoryview(arr)
print("memoryview:", mv.format, mv.itemsize, mv.nbytes, "| readonly:", mv.readonly)
mv[0] = 42.0  # ghi qua memoryview...
print("arr[0] sau khi ghi qua memoryview:", arr[0])  # ...ndarray thấy ngay

# bytearray -> numpy không sao chép (frombuffer).
raw = bytearray(8 * 4)
view = np.frombuffer(raw, dtype=np.float64)
view[2] = 3.25
print("byte 16..23 của bytearray:", raw[16:24].hex())


def nhan_ma_tran(a, b):
    return a @ b


print("Bytecode của `a @ b`:")
for ins in dis.get_instructions(nhan_ma_tran):
    if ins.opname.startswith(("LOAD_FAST", "BINARY_OP", "RETURN")):
        print(f"  {ins.opname:<20} {ins.argrepr}")
