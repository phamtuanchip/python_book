"""Module collections: Counter, defaultdict, deque, namedtuple; cùng heapq và bisect.

Chị Hà hỏi: "mặt hàng nào bán chạy nhất?", "mười giao dịch gần nhất là gì?".
"""
import bisect
import heapq
from collections import Counter, defaultdict, deque, namedtuple

ban_ra = ["vở", "bút bi", "vở", "thước", "vở", "bút bi", "SGK", "vở", "tẩy", "bút bi"]

print("1) Counter: đếm và lấy top")
dem = Counter(ban_ra)
print("   most_common(2):", dem.most_common(2))
dem.update(["thước", "thước"])
print("   sau update, thước =", dem["thước"], "| mặt hàng chưa bán (compas) =", dem["compas"])

print("\n2) defaultdict: gom nhóm không cần kiểm tra khóa")
GiaoDich = namedtuple("GiaoDich", ["ma", "cua_hang", "tien"])
ds = [GiaoDich("A001", 17, 45_000), GiaoDich("A002", 5, 25_000),
      GiaoDich("A003", 17, 30_000), GiaoDich("A004", 23, 12_000)]
theo_cua_hang: defaultdict[int, list[str]] = defaultdict(list)
for gd in ds:
    theo_cua_hang[gd.cua_hang].append(gd.ma)
print("  ", dict(theo_cua_hang))
print("   namedtuple vừa là tuple vừa có tên trường:", ds[0], ds[0].tien == ds[0][2])

print("\n3) deque(maxlen=3): cửa sổ trượt các giao dịch gần nhất")
gan_day: deque[str] = deque(maxlen=3)
for gd in ds:
    gan_day.append(gd.ma)
    print(f"   thêm {gd.ma}: {list(gan_day)}")
gan_day.appendleft("A000")           # O(1) ở cả hai đầu
print("   appendleft A000:", list(gan_day))

print("\n4) heapq: lấy k đơn lớn nhất mà không sắp xếp toàn bộ")
print("   nlargest(2):", heapq.nlargest(2, ds, key=lambda g: g.tien))

print("\n5) bisect: tra bậc chiết khấu trong list đã sắp xếp (O(log n))")
NGUONG = [500_000, 2_000_000, 10_000_000]
CHIET_KHAU = ["0%", "2%", "5%", "8%"]
for tong in [120_000, 500_000, 3_400_000, 25_000_000]:
    print(f"   đơn {tong:>10,} đ -> chiết khấu {CHIET_KHAU[bisect.bisect_right(NGUONG, tong)]}")
