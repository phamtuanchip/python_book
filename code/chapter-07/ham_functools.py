"""functools và operator: partial, reduce, cache/lru_cache, itemgetter, singledispatch."""
from decimal import Decimal
from functools import cache, lru_cache, partial, reduce, singledispatch
from operator import itemgetter, mul

print("1) partial: cố định trước một số đối số")
lam_tron_nghin = partial(round, ndigits=-3)
print("    lam_tron_nghin(1_249_678) =", lam_tron_nghin(1_249_678))
print("    bên trong:", lam_tron_nghin.func.__name__, lam_tron_nghin.args, lam_tron_nghin.keywords)
in_khong_xuong_dong = partial(print, end=" | ")
in_khong_xuong_dong("   A001"); in_khong_xuong_dong("A002"); print("A003")

print("\n2) reduce: gộp một dãy về một giá trị")
lai_kep = reduce(mul, [Decimal("1.01")] * 12)
print(f"    lãi 1%/tháng sau 12 tháng: x{lai_kep:.4f}")

print("\n3) cache: nhớ kết quả hàm thuần")
so_lan_tinh = 0


@cache
def phi_van_chuyen(tinh: str) -> int:
    global so_lan_tinh
    so_lan_tinh += 1
    return {"Hà Nội": 15_000, "Hải Phòng": 25_000}.get(tinh, 40_000)


for tinh in ["Hà Nội", "Hải Phòng", "Hà Nội", "Cần Thơ", "Hà Nội"]:
    phi_van_chuyen(tinh)
print("    5 lần gọi, tính thật", so_lan_tinh, "lần |", phi_van_chuyen.cache_info())


@lru_cache(maxsize=2)
def tra_gia(ma: str) -> int:
    return len(ma) * 1000


for ma in ["VO", "BUT", "VO", "THUOC", "BUT"]:
    tra_gia(ma)
print("    lru_cache(maxsize=2):", tra_gia.cache_info())

print("\n4) itemgetter: key nhanh và rõ hơn lambda cho tuple/dict")
ds = [("A002", 5, 25_000), ("A001", 17, 45_000), ("A003", 17, 30_000)]
print("    theo (cửa hàng, tiền):", sorted(ds, key=itemgetter(1, 2)))

print("\n5) singledispatch: chọn cài đặt theo kiểu của đối số đầu")


@singledispatch
def chuan_hoa_tien(x: object) -> Decimal:
    raise TypeError(f"không đọc được tiền từ {type(x).__name__}")


@chuan_hoa_tien.register
def _(x: int) -> Decimal:
    return Decimal(x)


@chuan_hoa_tien.register
def _(x: str) -> Decimal:
    return Decimal(x.replace(".", "").replace("đ", "").strip())


for gia_tri in [45_000, "25.000 đ", 3.5]:
    try:
        print("   ", repr(gia_tri), "->", chuan_hoa_tien(gia_tri))
    except TypeError as loi:
        print("   ", repr(gia_tri), "-> TypeError:", loi)
