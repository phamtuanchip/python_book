"""Góc chuyên sâu: đo bộ nhớ của list/dict/set bằng sys.getsizeof.

- list cấp dư (over-allocation) để append trung bình O(1).
- dict "compact": mảng chỉ số thưa + mảng mục dày, giữ thứ tự chèn.
- set: bảng băm thưa, phình theo bậc khi đầy.
Số byte phụ thuộc phiên bản và kiến trúc (đây là CPython 3.15, 64 bit).
"""
import struct
import sys

print(f"CPython {sys.version_info.major}.{sys.version_info.minor}, con trỏ {struct.calcsize('P')} byte")


def cong_thuc_list(n: int) -> int:
    """Công thức trong Objects/listobject.c (list_resize) khi append phần tử thứ n."""
    return (n + (n >> 3) + 6) & ~3


def cong_thuc_dict(o: int, khoa_str: bool = False) -> int:
    """Ước lượng getsizeof(dict) có o ô: vỏ + đầu keys + mảng chỉ số + mảng mục."""
    byte_chi_so = 1 if o <= 128 else 2
    co_dung = 2 * o // 3
    return 64 + 32 + o * byte_chi_so + co_dung * (16 if khoa_str else 24)

print("\n1) list: các mốc dung lượng (số ô con trỏ đã cấp) khi append lần lượt")
xs: list[int] = []
rong = sys.getsizeof(xs)
moc = []
for i in range(80):
    o_cap = (sys.getsizeof(xs) - rong) // 8
    if not moc or moc[-1][1] != o_cap:
        moc.append((len(xs), o_cap))
    xs.append(i)
print(f"   list rỗng: {rong} byte")
print("   (độ dài lúc đổi -> số ô):", ", ".join(f"{n}->{c}" for n, c in moc))
print("   công thức (n + n//8 + 6) & ~3 khớp mọi mốc:", all(c == cong_thuc_list(n) for n, c in moc[1:]))
print("   list(range(17)) có số ô:", (sys.getsizeof(list(range(17))) - rong) // 8, "(gần vừa khít, không theo mốc)")

print("\n2) getsizeof chỉ đo phần vỏ, không đo phần tử")
so_lon = [10**100] * 3
print(f"   list 3 con trỏ: {sys.getsizeof(so_lon)} byte; mỗi int 10**100: {sys.getsizeof(10**100)} byte")

print("\n3) dict: kích thước nhảy bậc khi số khóa vượt 2/3 số ô")
d: dict[int, int] = {}
truoc = None
for i in range(90):
    s = sys.getsizeof(d)
    if s != truoc:
        print(f"   {len(d):>3} khóa -> {s:>5} byte")
        truoc = s
    d[i] = i
print("   ước lượng 8/16/128/256 ô:", [cong_thuc_dict(o) for o in (8, 16, 128, 256)])
khoa_chuoi = {f"k{i}": i for i in range(5)}
print(f"   5 khóa str: {sys.getsizeof(khoa_chuoi)} byte (ước lượng {cong_thuc_dict(8, True)}) — mục không lưu hash")

print("\n4) set: thưa hơn dict (không có mảng mục dày riêng)")
s_: set[int] = set()
truoc = None
for i in range(90):
    z = sys.getsizeof(s_)
    if z != truoc:
        print(f"   {len(s_):>3} phần tử -> {z:>5} byte")
        truoc = z
    s_.add(i)

print("\n5) Cùng 1.000 số nguyên trong bốn container (chỉ tính vỏ):")
du_lieu = range(1000)
for ten, obj in [("tuple", tuple(du_lieu)), ("list", list(du_lieu)),
                 ("set", set(du_lieu)), ("dict", dict.fromkeys(du_lieu))]:
    print(f"   {ten:<5} {sys.getsizeof(obj):>6} byte")
