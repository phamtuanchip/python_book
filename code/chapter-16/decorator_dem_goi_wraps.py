"""Decorator từ con số không: hàm nhận hàm, trả về hàm; vì sao cần functools.wraps.

Decorator `dem_goi` đếm số lần gọi và ghi lại đối số — không đo thời gian để output
tất định.
"""
import functools
import inspect
from collections.abc import Callable


def dem_goi_tran(f):                       # phiên bản "trần", thiếu wraps
    def boc(*args, **kwargs):
        boc.so_lan += 1
        return f(*args, **kwargs)
    boc.so_lan = 0
    return boc


def dem_goi[**P, R](f: Callable[P, R]) -> Callable[P, R]:
    """Phiên bản đúng: wraps chép __name__, __doc__, __wrapped__..."""
    @functools.wraps(f)
    def boc(*args: P.args, **kwargs: P.kwargs) -> R:
        boc.so_lan += 1                     # type: ignore[attr-defined]
        print(f"  -> gọi {f.__name__}{args}")
        return f(*args, **kwargs)
    boc.so_lan = 0                          # type: ignore[attr-defined]
    return boc


@dem_goi_tran
def tong_tran(a: int, b: int) -> int:
    """Cộng hai khoản tiền."""
    return a + b


@dem_goi
def tong(a: int, b: int) -> int:
    """Cộng hai khoản tiền."""
    return a + b


print("1. Cú pháp @ chỉ là: tong = dem_goi(tong)")
tong(45000, 25000)
tong(70000, 30000)
print("   số lần gọi:", tong.so_lan)
print("2. Không có wraps:", tong_tran.__name__, "|", tong_tran.__doc__,
      "|", inspect.signature(tong_tran))
print("   Có wraps      :", tong.__name__, "|", tong.__doc__, "|", inspect.signature(tong))
print("3. __wrapped__ trỏ về hàm gốc:", tong.__wrapped__(1, 2),
      "(không đi qua bộ đếm, so_lan vẫn =", tong.so_lan, ")")


def chong(*decos):
    """Áp nhiều decorator: @a @b def f  ==  f = a(b(f)) — từ dưới lên."""
    def ap(f):
        for d in reversed(decos):
            f = d(f)
        return f
    return ap


def the(ten):
    def deco(f):
        @functools.wraps(f)
        def boc(*a):
            return f"<{ten}>{f(*a)}</{ten}>"
        return boc
    return deco


@the("b")
@the("i")
def chao(ten: str) -> str:
    return f"Chào {ten}"


print("4. Thứ tự xếp chồng:", chao("Lan"), "==", chong(the("b"), the("i"))(lambda t: f"Chào {t}")("Lan"))
