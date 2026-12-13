"""Góc chuyên sâu: a.x đi qua những bước nào, và CPython tăng tốc ra sao.

Minh họa: thứ tự tra cứu thuộc tính (data descriptor > __dict__ của đối
tượng > non-data descriptor / thuộc tính lớp), và interpreter chuyên biệt
hóa (PEP 659) thay LOAD_ATTR bằng biến thể nhanh tùy kiểu đối tượng.
"""
import dis


class DataDesc:
    """Có __set__ -> data descriptor: thắng cả __dict__ của đối tượng."""

    def __get__(self, obj, objtype=None):
        return "từ data descriptor"

    def __set__(self, obj, value):
        raise AttributeError("chỉ đọc")


class NonDataDesc:
    """Chỉ có __get__ (như function) -> thua __dict__ của đối tượng."""

    def __get__(self, obj, objtype=None):
        return "từ non-data descriptor"


class Mau:
    a = DataDesc()
    b = NonDataDesc()
    c = "từ thuộc tính lớp"


m = Mau()
m.__dict__.update(a="từ __dict__", b="từ __dict__", c="từ __dict__")
for ten in "abc":
    print(f"m.{ten} -> {getattr(m, ten)}")


class Thuong:
    def __init__(self, x):
        self.x = x


class CoSlots:
    __slots__ = ("x",)

    def __init__(self, x):
        self.x = x


def doc_x(o):
    return o.x


def bien_the_load_attr(lop) -> str:
    """Chạy nóng hàm rồi xem LOAD_ATTR đã được chuyên biệt hóa thành gì."""
    f = type(doc_x)(doc_x.__code__, globals())  # bản sao hàm, bộ đếm riêng
    o = lop(1)
    for _ in range(1000):
        f(o)
    for ins in dis.get_instructions(f, adaptive=True):
        if ins.opname.startswith("LOAD_ATTR"):
            return ins.opname
    return "?"


print("Thuong  :", bien_the_load_attr(Thuong))
print("CoSlots :", bien_the_load_attr(CoSlots))
print("chưa chạy:", [i.opname for i in dis.get_instructions(doc_x) if "ATTR" in i.opname])
