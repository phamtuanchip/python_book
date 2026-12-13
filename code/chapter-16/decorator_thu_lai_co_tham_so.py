"""Decorator có tham số: @thu_lai(so_lan=3, loi=(TimeoutError,)) — ba tầng hàm.

API cửa hàng giả lập "chập chờn": lần gọi thứ 1 và 2 hỏng, lần 3 thành công.
Thời gian chờ giữa các lần được gom vào danh sách thay vì sleep thật.
"""
import functools
from collections.abc import Callable

nhat_ky_cho: list[float] = []


def thu_lai(so_lan: int = 3, loi: tuple[type[BaseException], ...] = (Exception,),
            cho_ban_dau: float = 0.5, ngu: Callable[[float], None] = nhat_ky_cho.append):
    """Tầng 1: nhận cấu hình, trả về decorator."""
    if so_lan < 1:
        raise ValueError("so_lan phải >= 1")

    def decorator(f):                       # Tầng 2: nhận hàm
        @functools.wraps(f)
        def boc(*args, **kwargs):           # Tầng 3: chạy mỗi lần gọi
            cho = cho_ban_dau
            for lan in range(1, so_lan + 1):
                try:
                    return f(*args, **kwargs)
                except loi as e:
                    if lan == so_lan:
                        e.add_note(f"đã thử {so_lan} lần với {f.__name__}")
                        raise
                    print(f"  lần {lan} hỏng ({e}); chờ {cho}s rồi thử lại")
                    ngu(cho)
                    cho *= 2                # backoff lũy thừa
        return boc
    return decorator


so_lan_goi = {"cua_hang_17": 0}


@thu_lai(so_lan=3, loi=(TimeoutError,))
def doanh_thu_cua_hang(ma: int) -> int:
    so_lan_goi["cua_hang_17"] += 1
    if so_lan_goi["cua_hang_17"] < 3:
        raise TimeoutError(f"cửa hàng {ma} không phản hồi")
    return 1_250_000


print("1. kết quả:", doanh_thu_cua_hang(17), "| đã chờ:", nhat_ky_cho)


@thu_lai(so_lan=2, loi=(TimeoutError,))
def luon_hong() -> None:
    raise TimeoutError("mạng nội bộ đứt")


try:
    luon_hong()
except TimeoutError as e:
    print("2. bỏ cuộc:", e, "| ghi chú:", e.__notes__)


@thu_lai(loi=(TimeoutError,))
def sai_du_lieu() -> None:
    raise ValueError("ngày 31/02")          # lỗi dữ liệu: KHÔNG thử lại


try:
    sai_du_lieu()
except ValueError as e:
    print("3. lỗi không nằm trong danh sách -> ném ngay:", e)

try:
    @thu_lai                                # quên ngoặc: thu_lai nhận luôn hàm làm so_lan
    def quen_ngoac() -> int:
        return 1
except TypeError as e:
    print("4. quên ngoặc @thu_lai ->", type(e).__name__ + ":", e)
