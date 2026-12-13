"""list và tuple: chỉ số, cắt lát, thay đổi tại chỗ, bí danh (aliasing),
sao chép nông/sâu và mở gói tuple.
"""
import copy

gio_hang = ["vở 96 trang", "bút bi", "thước kẻ", "SGK Toán 5"]
print("1) Chỉ số và cắt lát")
print("   gio_hang[0]   =", gio_hang[0])
print("   gio_hang[-1]  =", gio_hang[-1])
print("   gio_hang[1:3] =", gio_hang[1:3])
print("   gio_hang[::-1]=", gio_hang[::-1])

print("\n2) list thay đổi tại chỗ; phương thức trả về None")
ket_qua = gio_hang.sort()
print("   gio_hang.sort() trả về", ket_qua, "| gio_hang =", gio_hang)
gio_hang.append("tẩy")
gio_hang[1:3] = ["bút chì"]           # gán cho lát cắt: thay 2 phần tử bằng 1
print("   sau append + gán lát cắt:", gio_hang)

print("\n3) Bí danh: hai tên, một đối tượng")
cua_lan = ["A001", "A002"]
cua_tu = cua_lan                     # không sao chép gì cả
cua_tu.append("A003")
print("   cua_lan =", cua_lan, "| cua_lan is cua_tu:", cua_lan is cua_tu)

print("\n4) Bẫy [[0] * 3] * 3: ba hàng là cùng một list")
bang_sai = [[0] * 3] * 3
bang_sai[0][0] = 99
bang_dung = [[0] * 3 for _ in range(3)]
bang_dung[0][0] = 99
print("   bang_sai  =", bang_sai)
print("   bang_dung =", bang_dung)

print("\n5) Sao chép nông và sâu")
don = {"ma": "A001", "mat_hang": ["vở", "bút"]}
nong = copy.copy(don)
sau = copy.deepcopy(don)
don["mat_hang"].append("thước")
print("   bản nông thấy 'thước'?", "thước" in nong["mat_hang"])
print("   bản sâu thấy 'thước'? ", "thước" in sau["mat_hang"])

print("\n6) tuple: bất biến, dùng làm bản ghi và để mở gói")
giao_dich = ("A001", "2026-12-01", "Sách", 45000)
ma, ngay, *_, tien = giao_dich
print(f"   {ma} ngày {ngay}: {tien:,} đ")
try:
    giao_dich[3] = 50000  # type: ignore[index]
except TypeError as loi:
    print("   TypeError:", loi)
cap = ([1, 2], "x")
cap[0].append(3)                     # tuple bất biến, nhưng list bên trong thì không
print("   tuple chứa list vẫn đổi được nội dung:", cap)
try:
    hash(cap)
except TypeError as loi:
    print("   hash(cap) -> TypeError:", loi)
