"""Thứ tự tra cứu thuộc tính: data descriptor > __dict__ instance > non-data descriptor.

Đồng thời cho thấy property và hàm (method) cũng chỉ là descriptor.
"""


class ChiDoc:
    """Non-data descriptor: chỉ có __get__."""

    def __get__(self, obj, objtype=None):
        return "từ non-data descriptor"


class CoGhi:
    """Data descriptor: có __get__ và __set__."""

    def __get__(self, obj, objtype=None):
        return "từ data descriptor"

    def __set__(self, obj, value):
        raise AttributeError("thuộc tính này chỉ đọc")


class CuaHang:
    a = ChiDoc()
    b = CoGhi()

    def chao(self):
        return "xin chào"

    @property
    def ten(self):
        return "Hoa Mai số 17"


ch = CuaHang()
ch.__dict__["a"] = "từ __dict__ instance"
ch.__dict__["b"] = "từ __dict__ instance"
print("a ->", ch.a)   # __dict__ thắng non-data descriptor
print("b ->", ch.b)   # data descriptor thắng __dict__

# property là data descriptor (có __set__ dù không khai báo setter).
p = vars(CuaHang)["ten"]
print("property có __get__/__set__:", hasattr(p, "__get__"), hasattr(p, "__set__"))
try:
    ch.ten = "khác"
except AttributeError as e:
    print("gán property không setter:", e)

# Hàm là non-data descriptor: __get__ tạo bound method.
ham = vars(CuaHang)["chao"]
print("hàm có __set__?", hasattr(ham, "__set__"))
bm = ham.__get__(ch, CuaHang)
print(type(bm).__name__, bm(), "| __self__ là ch:", bm.__self__ is ch)
ch.__dict__["chao"] = lambda: "bị che bởi __dict__"
print("ch.chao() ->", ch.chao())

# Cơ chế thật nằm trong object.__getattribute__ (viết bằng C).
print("CuaHang.__getattribute__ là của object:",
      CuaHang.__getattribute__ is object.__getattribute__)
