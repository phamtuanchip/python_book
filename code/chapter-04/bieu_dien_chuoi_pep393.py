"""Bên dưới CPython: một chuỗi tiếng Việt tốn bao nhiêu byte bộ nhớ?

Từ Python 3.3 (PEP 393), CPython chọn 1, 2 hoặc 4 byte cho MỖI ký tự tùy
ký tự "lớn nhất" trong chuỗi. Một chữ "ạ" (U+1EA1) làm cả chuỗi tốn gấp đôi.
"""
import sys
import timeit


def per_char_cost(sample: str, n: int = 1000) -> float:
    """Chi phí biên của một ký tự: so kích thước chuỗi n và 2n ký tự."""
    return (sys.getsizeof(sample * 2 * n) - sys.getsizeof(sample * n)) / (n * len(sample))


cases = [
    ("ASCII", "Hoa Mai"),
    ("Latin-1 (é)", "café"),
    ("Tiếng Việt", "Hoa Mai Hà Nội"),
    ("Có ạ (U+1EA1)", "Ngạc"),
    ("Có emoji", "Sổ nhỏ 📒"),
]
print(f"{'Loại':<15}{'max code point':>15}{'byte/ký tự':>12}{'getsizeof':>11}")
for label, s in cases:
    print(f"{label:<15}{max(map(ord, s)):>15}{per_char_cost(s):>12.0f}{sys.getsizeof(s):>11}")

print("\nChuỗi rỗng tốn:", sys.getsizeof(""), "byte (phần đầu PyObject)")

# Interning: CPython dùng chung các chuỗi giống định danh (tên biến, khóa dict).
a = "".join(["so", "_", "nho"])
b = "".join(["so", "_", "nho"])
print("Hai chuỗi ghép lúc chạy là một đối tượng?", a is b)
print("Sau sys.intern?                           ", sys.intern(a) is sys.intern(b))

# Ghép chuỗi: join tuyến tính; += trong vòng lặp phụ thuộc mẹo tối ưu của CPython.
words = ["Sách"] * 20_000


def concat_plus() -> str:
    out = ""
    for w in words:
        out += w
    return out


def concat_join() -> str:
    return "".join(words)


assert concat_plus() == concat_join()
t_plus = min(timeit.repeat(concat_plus, number=20, repeat=5))
t_join = min(timeit.repeat(concat_join, number=20, repeat=5))
print(f"\njoin nhanh hơn += khoảng {t_plus / t_join:.0f} lần (trên máy tác giả)")
