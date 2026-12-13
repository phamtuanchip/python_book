"""Cheat sheet chạy được: các tính năng mới của Python 3.12–3.15 trong một file.

Mỗi khối in một dòng ngắn để đối chiếu với bảng ở Chương 30.
"""
lazy import json                      # 3.15, PEP 810: chỉ nạp khi dùng lần đầu
import sys
from dataclasses import dataclass
from string.templatelib import Template

print("Python %d.%d" % sys.version_info[:2])

# 3.15, PEP 814: frozendict là built-in, bất biến và hash được.
GIA_SHIP = frozendict(noi_thanh=15_000, ngoai_thanh=30_000)
print("frozendict hash được:", hash(GIA_SHIP) == hash(frozendict(GIA_SHIP)))

# 3.15, PEP 661: sentinel built-in — "chưa truyền" khác với None.
MISSING = sentinel("MISSING")


def phi_ship(vung: str, mac_dinh: object = MISSING) -> object:
    gia = GIA_SHIP.get(vung, MISSING)
    if gia is MISSING:
        return "chưa cấu hình" if mac_dinh is MISSING else mac_dinh
    return gia


print("sentinel:", phi_ship("noi_thanh"), phi_ship("dao"), phi_ship("dao", None))

# 3.15, PEP 798: unpack trong comprehension.
don_theo_cua_hang = [["A001", "A002"], ["A003"]]
print("[*x for x in xs]:", [*ds for ds in don_theo_cua_hang])

# 3.14, PEP 750: t-string trả về Template, chưa ghép thành str.
ten = "Hoa Mai <số 17>"
t = t"Cửa hàng: {ten}"
print("t-string:", type(t) is Template, t.strings, [i.value for i in t.interpolations])

# 3.14, PEP 758: except nhiều kiểu không cần ngoặc.
try:
    int("31/02")
except ValueError, TypeError:
    print("except A, B: bắt được ValueError")


# 3.12, PEP 695: generic gọn, `type` alias.
type Tien = int


@dataclass(frozen=True, slots=True)
class Hop[T]:
    gia_tri: T


print("PEP 695:", Hop[Tien](70_000))

# 3.10: match theo cấu trúc.
match {"loai": "nhap", "so_dong": 3}:
    case {"loai": "nhap", "so_dong": int(n)} if n > 0:
        print(f"match: nhập {n} dòng")

# lazy import ở đầu file: json chỉ thật sự được nạp ở dòng dưới.
print("json đã nạp trước khi dùng?", "json" in sys.modules)
print("json:", json.dumps(dict(GIA_SHIP), sort_keys=True))
print("json đã nạp sau khi dùng?", "json" in sys.modules)
