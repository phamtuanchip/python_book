"""Bẫy giá trị mặc định khả biến: mặc định được tính MỘT lần, lúc chạy lệnh def.

Cách sửa quen thuộc dùng None; khi None là một giá trị hợp lệ thì dùng
sentinel riêng — built-in sentinel() (từ Python 3.15, PEP 661).
"""


def ghi_loi_sai(thong_bao: str, nhat_ky: list[str] = []) -> list[str]:
    nhat_ky.append(thong_bao)
    return nhat_ky


print("1) Hai lần gọi độc lập lại dùng chung một list:")
print("   cửa hàng 17:", ghi_loi_sai("dòng 15: số tiền âm"))
print("   cửa hàng 5: ", ghi_loi_sai("dòng 12: thiếu mã"))
print("   __defaults__ đang giữ:", ghi_loi_sai.__defaults__)


def ghi_loi(thong_bao: str, nhat_ky: list[str] | None = None) -> list[str]:
    if nhat_ky is None:
        nhat_ky = []          # tạo list mới mỗi lần gọi
    nhat_ky.append(thong_bao)
    return nhat_ky


print("\n2) Sửa bằng None:")
print("   cửa hàng 17:", ghi_loi("dòng 15: số tiền âm"))
print("   cửa hàng 5: ", ghi_loi("dòng 12: thiếu mã"))

THIEU = sentinel("THIEU")


def lay_ghi_chu(dong: dict[str, str | None], mac_dinh: object = THIEU) -> str | None:
    """None là giá trị hợp lệ (ô trống), nên cần một dấu hiệu 'không truyền' khác None."""
    if "ghi_chu" in dong:
        return dong["ghi_chu"]
    if mac_dinh is THIEU:
        raise KeyError("dòng không có cột ghi_chu và không có mặc định")
    return mac_dinh  # type: ignore[return-value]


print("\n3) sentinel (PEP 661):", repr(THIEU), "| kiểu:", type(THIEU).__name__)
print("   ô trống trả về:", lay_ghi_chu({"ghi_chu": None}))
print("   mặc định None: ", lay_ghi_chu({}, None))
try:
    lay_ghi_chu({})
except KeyError as loi:
    print("   không mặc định -> KeyError:", loi)

print("\n4) Mặc định được tính lúc def, không phải lúc gọi:")
dem = 0


def tang() -> int:
    global dem
    dem += 1
    return dem


def f(x: int = tang()) -> int:
    return x


print("   f(), f(), f() =", f(), f(), f(), "| tang() đã chạy", dem, "lần")
