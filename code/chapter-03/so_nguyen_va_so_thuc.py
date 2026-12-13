"""int không bao giờ tràn; float là số nhị phân xấp xỉ theo IEEE 754.

Đây là lý do 0.1 + 0.2 != 0.3 và round(2.675, 2) cho 2.67.
"""
import math
import sys

print("int lớn tùy ý   :", 2**100)
print("Phép chia       :", 7 / 2, 7 // 2, 7 % 2, -7 // 2)
print("Dấu _ cho dễ đọc:", 2_400_000 == 2400000)

print("\n0.1 + 0.2       :", 0.1 + 0.2)
print("== 0.3 ?        :", 0.1 + 0.2 == 0.3)
print("math.isclose    :", math.isclose(0.1 + 0.2, 0.3))
print("0.1 thật ra là  :", f"{0.1:.25f}")
print("tỉ số nguyên    :", (0.1).as_integer_ratio())
print("round(2.675, 2) :", round(2.675, 2))
print("round(0.5), round(1.5), round(2.5):", round(0.5), round(1.5), round(2.5))

print("\nfloat lớn nhất  :", sys.float_info.max)
print("số chữ số tin cậy:", sys.float_info.dig)
print("2**53 + 1 qua float:", float(2**53 + 1) == float(2**53))
print("int(1e20) == 10**20:", int(1e20) == 10**20, "| int(1e23) == 10**23:", int(1e23) == 10**23)
