"""Bên dưới CPython: một số nguyên tốn bao nhiêu byte, ai đang giữ nó?

Mọi giá trị là một PyObject trên heap: có bộ đếm tham chiếu (refcount) và
con trỏ tới kiểu. int lưu theo các "chữ số" 30 bit; số càng lớn càng tốn.
"""
import sys

print("Kích thước (byte) trên CPython 64 bit:")

for label, value in [("0", 0), ("1", 1), ("2**30 - 1", 2**30 - 1), ("2**30", 2**30),
                     ("2**60", 2**60), ("2**90", 2**90), ("0.1", 0.1), ("True", True)]:
    print(f"  {label:<10} {sys.getsizeof(value):>3}")

# Bộ nhớ đệm số nguyên nhỏ: các số nhỏ được tạo sẵn và dùng chung.
# Dò biên của bộ đệm thay vì tin vào con số trong sách cũ (từng là 256).
def cached(n: int) -> bool:
    return int(str(n)) is int(str(n))   # int(str(...)) tránh hằng số bị gộp lúc biên dịch


upper = next(n for n in range(0, 100_000) if not cached(n)) - 1
lower = next(n for n in range(0, -100, -1) if not cached(n)) + 1
print(f"\nBộ đệm số nguyên nhỏ trên bản này: {lower}..{upper}")
c = int(str(upper + 1))

# Đối tượng bất tử (PEP 683, từ 3.12): None, True, số nhỏ không bao giờ bị giải phóng.
print("None bất tử:", sys._is_immortal(None), f"| {upper + 1} bất tử:", sys._is_immortal(c))

prices = [45_000.5]
before = sys.getrefcount(prices)   # +1 vì chính lời gọi getrefcount giữ một tham chiếu
alias = prices
after = sys.getrefcount(prices)
print("refcount tăng khi gắn thêm tên:", after - before)
del alias
print("refcount sau del alias trở về:", sys.getrefcount(prices) == before)
