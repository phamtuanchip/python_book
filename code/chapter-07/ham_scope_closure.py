"""Phạm vi LEGB, global/nonlocal, closure và bẫy "late binding" trong vòng lặp."""

ty_le_vat = 0.08                     # G: global của module


def tinh_vat(so_tien: int) -> float:
    # L: so_tien; G: ty_le_vat; B: round (built-in)
    return round(so_tien * ty_le_vat)


print("1) LEGB: tinh_vat(45_000) =", tinh_vat(45_000))


def lam_sai() -> None:
    try:
        ty_le_vat += 0.02            # gán => ty_le_vat là biến CỤC BỘ của hàm này
    except UnboundLocalError as loi:
        print("2) UnboundLocalError:", loi)


lam_sai()


def tao_bo_dem(ten: str):
    """Closure: hàm con nhớ biến 'dem' của hàm cha (phạm vi E)."""
    dem = 0

    def dem_them(so: int = 1) -> str:
        nonlocal dem                 # cho phép gán biến của hàm bao ngoài
        dem += so
        return f"{ten}: {dem}"

    return dem_them


cua_hang_17 = tao_bo_dem("cửa hàng 17")
cua_hang_5 = tao_bo_dem("cửa hàng 5")
cua_hang_17(); cua_hang_17()
print("\n3) Closure giữ trạng thái riêng:", cua_hang_17(), "|", cua_hang_5())
print("   biến tự do:", cua_hang_17.__code__.co_freevars,
      "| giá trị trong cell:", [c.cell_contents for c in cua_hang_17.__closure__])

print("\n4) Late binding: closure nhớ BIẾN, không nhớ GIÁ TRỊ")
nhan_sai = [lambda tien: tien * he_so for he_so in (1, 2, 3)]
print("   sai: ", [f(100) for f in nhan_sai])
nhan_dung = [lambda tien, he_so=he_so: tien * he_so for he_so in (1, 2, 3)]
print("   đúng:", [f(100) for f in nhan_dung])

print("\n5) Hàm là đối tượng: truyền như dữ liệu")
giao_dich = [("A001", 45_000), ("A002", 25_000), ("A003", 30_000)]
print("   sorted theo tiền giảm dần:", sorted(giao_dich, key=lambda gd: gd[1], reverse=True))
quy_tac = {"vat": tinh_vat, "phi_ship": lambda t: 0 if t >= 300_000 else 15_000}
for ten, ham in quy_tac.items():
    print(f"   {ten}({45_000}) = {ham(45_000)}  [{ham.__name__}]")
