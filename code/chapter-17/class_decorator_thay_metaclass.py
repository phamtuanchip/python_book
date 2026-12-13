"""Ba cách thêm hành vi cho lớp, xếp từ nhẹ tới nặng.

Yêu cầu: mọi lớp "bản ghi" phải có __repr__ liệt kê các trường đã khai báo
kiểu, và đếm được số trường. Làm bằng class decorator, __init_subclass__,
và metaclass — rồi xem metaclass gây xung đột thế nào.
"""
import abc


def ban_ghi(cls):
    """Class decorator: nhận lớp đã tạo xong, sửa rồi trả về."""
    truong = tuple(cls.__annotations__)

    def __repr__(self):
        noi_dung = ", ".join(f"{t}={getattr(self, t)!r}" for t in truong)
        return f"{cls.__name__}({noi_dung})"

    cls.__repr__ = __repr__
    cls.TRUONG = truong
    return cls


@ban_ghi
class CuaHang:
    ma: str
    ten: str

    def __init__(self, ma, ten):
        self.ma, self.ten = ma, ten


print("decorator:", CuaHang("CH17", "Hoa Mai Cầu Giấy"), CuaHang.TRUONG)


class BanGhi:
    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        cls.TRUONG = tuple(cls.__annotations__)


class MatHang(BanGhi):
    ma: str
    gia: int


print("__init_subclass__:", MatHang.TRUONG)


class MetaBanGhi(type):
    def __new__(mcls, name, bases, ns):
        cls = super().__new__(mcls, name, bases, ns)
        cls.TRUONG = tuple(cls.__annotations__)
        return cls


class GiaoDich(metaclass=MetaBanGhi):
    ma: str
    tien: int


print("metaclass:", GiaoDich.TRUONG)

# Metaclass "lây" sang mọi lớp con và xung đột với metaclass khác (ABCMeta).
try:
    class NguonDuLieu(GiaoDich, abc.ABC):
        pass
except TypeError as e:
    print("xung đột metaclass:", e)


class MetaKetHop(MetaBanGhi, abc.ABCMeta):
    pass


class NguonDuLieu(GiaoDich, abc.ABC, metaclass=MetaKetHop):
    vi_tri: str


print("sau khi ghép metaclass:", type(NguonDuLieu).__name__, NguonDuLieu.TRUONG)
