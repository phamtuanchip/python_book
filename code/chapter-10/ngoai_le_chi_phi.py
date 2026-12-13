"""Góc chuyên sâu: try gần như miễn phí, raise thì không; traceback giữ
frame sống. Đo bằng timeit, in tỉ lệ làm tròn (số đo trên máy tác giả).
"""
import dis
import io
import sys
import timeit
import weakref
from contextlib import redirect_stdout


def co_try(x: str) -> int:
    try:
        return int(x)
    except ValueError:
        return -1


# 1) Bytecode: không có lệnh "vào try" nào; chỉ có bảng ngoại lệ bên cạnh.
buf = io.StringIO()
with redirect_stdout(buf):
    dis.dis(co_try)
dong = buf.getvalue().splitlines()
print("có SETUP_FINALLY trong bytecode?", any("SETUP_FINALLY" in ln for ln in dong))
i = dong.index("ExceptionTable:")
print("\n".join(dong[i:i + 3]))
print("co_exceptiontable:", len(co_try.__code__.co_exceptiontable), "byte")


# 2) Chi phí: try không lỗi vs không try; raise+bắt vs kiểm tra trước (LBYL).
def khong_try(x: str) -> int:
    return int(x)


def lbyl(x: str) -> int:
    return int(x) if x.isdigit() else -1


def lenh(f) -> list[str]:
    return [i.opname for i in dis.get_instructions(f)]


# Đường "không lỗi" của co_try = bytecode của khong_try, chỉ thêm một NOP.
print("đường không lỗi:", lenh(co_try)[:6])
print("hàm không try  :", lenh(khong_try))

N = 500_000
g = globals()
t_khong = min(timeit.repeat('khong_try("45000")', globals=g, number=N, repeat=7))
t_try = min(timeit.repeat('co_try("45000")', globals=g, number=N, repeat=7))
t_raise = min(timeit.repeat('co_try("31/02")', globals=g, number=N, repeat=7))
t_lbyl = min(timeit.repeat('lbyl("31/02")', globals=g, number=N, repeat=7))
print("try khi không lỗi chênh dưới 30%:", abs(t_try / t_khong - 1) < 0.30)
print("raise + bắt chậm hơn kiểm tra trước ít nhất 3 lần:", t_raise / t_lbyl >= 3)


# 3) Biến "as exc" bị xóa khi ra khỏi except (tránh vòng tham chiếu).
try:
    int("x")
except ValueError as exc:
    pass
print("exc còn tồn tại sau except?", "exc" in globals())


# 4) Traceback giữ frame -> giữ mọi biến cục bộ của frame đó.
class KhoiDuLieu:
    """Đại diện cho 4.812 dòng đã đọc vào bộ nhớ."""


def doc_roi_loi():
    du_lieu = KhoiDuLieu()  # biến cục bộ  # noqa: F841
    raise ValueError("ngày 31/02")


try:
    doc_roi_loi()
except ValueError as e:
    luu = e  # cất ngoại lệ lại để "báo sau"
    ref = weakref.ref(luu.__traceback__.tb_next.tb_frame.f_locals["du_lieu"])
print("dữ liệu còn sống khi còn giữ ngoại lệ?", ref() is not None)
luu.__traceback__ = None  # hoặc del luu
print("dữ liệu còn sống sau khi bỏ traceback?", ref() is not None)
print("sys.exception() ngoài except:", sys.exception())
