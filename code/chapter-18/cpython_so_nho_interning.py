"""Small int cache, interning chuỗi và kích thước đối tượng (sys.getsizeof).

Phạm vi cache được dò lúc chạy chứ không ghi cứng, vì nó là chi tiết cài đặt.
"""
import sys


def la_cung_doi_tuong(n: int) -> bool:
    # int(str(n)) tạo số lúc chạy, tránh việc trình biên dịch gộp hằng số.
    return int(str(n)) is int(str(n))


cache = [n for n in range(-100, 5000) if la_cung_doi_tuong(n)]
print(f"Python {sys.version_info.major}.{sys.version_info.minor}: "
      f"int được cache từ {cache[0]} tới {cache[-1]}")

# Interning: chuỗi giống định danh trong mã nguồn được intern tự động.
s1 = "tong_doanh_thu"
s2 = "".join(["tong_", "doanh_thu"])
print("chuỗi ghép lúc chạy cùng đối tượng?", s1 is s2)
print("sau sys.intern?", sys.intern(s2) is s1)

# Kích thước đối tượng (byte, bản 64 bit). Không gồm đối tượng được trỏ tới.
mau = {
    "int 0": 0,
    "int 2**30": 2**30,
    "int 2**100": 2**100,
    "float": 1.5,
    "str rỗng": "",
    "str 'Hoa Mai'": "Hoa Mai",
    "str 'Hoà Mai' (có dấu)": "Hoà Mai",
    "tuple rỗng": (),
    "list rỗng": [],
    "dict rỗng": {},
    "Decimal": __import__("decimal").Decimal("45000"),
}
for ten, gt in mau.items():
    print(f"  {ten:<24} {sys.getsizeof(gt):>4} byte")

# list tăng dung lượng theo bậc (over-allocation) để append trung bình O(1).
ds, moc = [], []
for i in range(40):
    truoc = sys.getsizeof(ds)
    ds.append(i)
    if sys.getsizeof(ds) != truoc:
        moc.append(len(ds))
print("list cấp phát lại khi len đạt:", moc)
