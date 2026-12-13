"""Bên dưới: CPython chuyên biệt hóa LOAD_ATTR theo loại thuộc tính, và chi phí đo được.

So sánh bốn cách đọc một thuộc tính: __dict__ thường, __slots__, property,
và descriptor viết bằng Python. Chỉ in kết luận so sánh, không in số đo thô.
"""
import dis
import io
import timeit


class Dem:
    def __get__(self, obj, objtype=None):
        return obj._x if obj is not None else self


class Thuong:
    def __init__(self):
        self.x = 1


class CoSlots:
    __slots__ = ("x",)

    def __init__(self):
        self.x = 1


class CoProperty:
    def __init__(self):
        self._x = 1

    @property
    def x(self):
        return self._x


class CoDescriptor:
    x = Dem()

    def __init__(self):
        self._x = 1


def lenh_va_thoi_gian(lop) -> tuple[str, float]:
    """Mỗi lớp một hàm đọc riêng để lệnh LOAD_ATTR chỉ thấy một kiểu (monomorphic)."""
    def doc_rieng(o):
        return o.x
    obj = lop()
    for _ in range(100):
        doc_rieng(obj)
    buf = io.StringIO()
    dis.dis(doc_rieng, adaptive=True, file=buf)
    lenh = next(d.split()[0] for d in buf.getvalue().splitlines() if "LOAD_ATTR" in d)
    t = min(timeit.repeat("f(o)", globals={"f": doc_rieng, "o": obj}, number=300_000, repeat=7))
    return lenh, t


ket_qua = {lop.__name__: lenh_va_thoi_gian(lop)
           for lop in (Thuong, CoSlots, CoProperty, CoDescriptor)}
for ten, (lenh, _) in ket_qua.items():
    print(f"{ten:<13} được chuyên biệt hóa thành {lenh}")
t = {ten: tg for ten, (_, tg) in ket_qua.items()}
print("descriptor Python chậm hơn thuộc tính thường?", t["CoDescriptor"] > 1.2 * t["Thuong"])
print("descriptor Python chậm hơn property?        ", t["CoDescriptor"] > t["CoProperty"])
