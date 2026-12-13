"""frozendict — dict bất biến, có sẵn trong builtins (từ Python 3.15, PEP 814).

Dùng cho cấu hình không được phép sửa và làm khóa của dict/phần tử của set.
"""
from collections.abc import Mapping
from types import MappingProxyType

BANG_GIA = frozendict({"vở 96 trang": 12_000, "bút bi": 5_000})
print("BANG_GIA =", BANG_GIA)
print("isinstance(BANG_GIA, dict):", isinstance(BANG_GIA, dict))
print("isinstance(BANG_GIA, Mapping):", isinstance(BANG_GIA, Mapping))

try:
    BANG_GIA["bút bi"] = 1  # type: ignore[index]
except TypeError as loi:
    print("Gán phần tử -> TypeError:", loi)

# Toán tử | trả về frozendict MỚI, bản cũ giữ nguyên.
bang_moi = BANG_GIA | {"thước kẻ": 7_000}
print("BANG_GIA | {...} ->", type(bang_moi).__name__, len(bang_moi), "mục; bản cũ vẫn", len(BANG_GIA))

print("\nfrozendict hashable nên làm khóa được:")
bo_loc_1 = frozendict(cua_hang=17, thang=12)
bo_loc_2 = frozendict(thang=12, cua_hang=17)     # thứ tự khác, vẫn bằng nhau
cache = {bo_loc_1: "45.000 đ"}
print("   bo_loc_1 == bo_loc_2:", bo_loc_1 == bo_loc_2)
print("   tra cache bằng bo_loc_2:", cache[bo_loc_2])
print("   so với dict thường:", frozendict(a=1) == {"a": 1})

print("\nNông: giá trị bên trong không bị đóng băng")
fd = frozendict(ds=[1, 2])
fd["ds"].append(3)
print("   fd =", fd)
try:
    hash(fd)
except TypeError as loi:
    print("   hash(fd) -> TypeError:", loi)

print("\nSo với MappingProxyType (chỉ là 'khung nhìn' chỉ đọc):")
goc = {"vở": 12_000}
khung_nhin = MappingProxyType(goc)
dong_bang = frozendict(goc)
goc["vở"] = 99_000
print("   khung_nhin thấy thay đổi:", khung_nhin["vở"])
print("   frozendict giữ bản chụp: ", dong_bang["vở"])
try:
    hash(khung_nhin)
except TypeError as loi:
    print("   hash(MappingProxyType) -> TypeError:", loi)
