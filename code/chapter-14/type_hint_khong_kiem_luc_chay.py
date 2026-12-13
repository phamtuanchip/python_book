"""Type hint không được CPython kiểm tra lúc chạy — và một "bộ kiểm" mini tự viết.

Lỗi thật của Lan: amount_vnd đọc từ CSV là str, cộng vào tổng bằng `+=`.
Với int thì TypeError; nhưng nếu tổng khởi tạo là "" thì Python vui vẻ nối chuỗi.
"""
import functools
import inspect
from typing import get_type_hints


def cong_doanh_thu(cac_dong: list[int]) -> int:
    return sum(cac_dong)


def noi_nham(cac_dong: list[str]) -> str:
    tong = ""
    for x in cac_dong:
        tong += x  # không lỗi gì cả — chỉ ra kết quả sai
    return tong


# 1) Chú thích kiểu chỉ là siêu dữ liệu: gọi sai kiểu vẫn chạy (hoặc vỡ ở chỗ khác).
print("1.", noi_nham(["45000", "25000"]))
try:
    cong_doanh_thu(["45000", "25000"])  # type: ignore[list-item]
except TypeError as e:
    print("   cong_doanh_thu(list[str]) ->", type(e).__name__ + ":", e)


# 2) Annotation nằm ở đâu? Trong __annotations__, đọc được lúc chạy.
print("2.", get_type_hints(cong_doanh_thu))


# 3) Một decorator kiểm kiểu tối giản (chỉ kiểu "trơn" như int, str).
def kiem_kieu(f):
    hints = get_type_hints(f)
    sig = inspect.signature(f)

    @functools.wraps(f)
    def boc(*args, **kwargs):
        for ten, gia_tri in sig.bind(*args, **kwargs).arguments.items():
            kieu = hints.get(ten)
            if isinstance(kieu, type) and not isinstance(gia_tri, kieu):
                raise TypeError(f"{f.__name__}(): {ten} phải là {kieu.__name__}, "
                                f"nhận {type(gia_tri).__name__}")
        return f(*args, **kwargs)
    return boc


@kiem_kieu
def cong_hai(a: int, b: int) -> int:
    return a + b


print("3.", cong_hai(45000, 25000))
try:
    cong_hai(45000, "25000")
except TypeError as e:
    print("   ", e)
