"""Metaclass: theo dõi thứ tự các bước Python tạo một lớp.

class X(...): ... thực chất là: chọn metaclass -> __prepare__ -> chạy thân lớp
-> metaclass(name, bases, namespace) -> __set_name__ -> __init_subclass__.
"""


class Ghi:
    def __set_name__(self, owner, name):
        print(f"  4. __set_name__({owner.__name__}, {name!r})")


class MetaTheoDoi(type):
    @classmethod
    def __prepare__(mcls, name, bases, **kw):
        print(f"  1. __prepare__({name!r}) -> namespace rỗng")
        return {}

    def __new__(mcls, name, bases, ns, **kw):
        print(f"  3. Meta.__new__({name!r}), khóa: {[k for k in ns if not k.startswith('__')]}")
        return super().__new__(mcls, name, bases, ns, **kw)

    def __init__(cls, name, bases, ns, **kw):
        print(f"  6. Meta.__init__({name!r})")
        super().__init__(name, bases, ns, **kw)

    def __call__(cls, *args, **kwargs):
        print(f"  * Meta.__call__: tạo instance của {cls.__name__}")
        return super().__call__(*args, **kwargs)


print("Định nghĩa lớp Goc (lớp gốc, chưa có lớp cha dùng __init_subclass__):")


class Goc(metaclass=MetaTheoDoi):
    def __init_subclass__(cls, **kw):
        print(f"  5. __init_subclass__({cls.__name__})")
        super().__init_subclass__(**kw)


print("Định nghĩa lớp BaoCao:")


class BaoCao(Goc):
    print("  2. đang chạy thân lớp")
    truong = Ghi()

    def chay(self):
        return "ok"


print("type(BaoCao) =", type(BaoCao).__name__, "| type(type) =", type(type).__name__)
bc = BaoCao()
print("bc.chay() =", bc.chay())

# Lớp cũng có thể tạo động: type(tên, các lớp cha, namespace).
Dong = type("Dong", (), {"ma": "A001", "__repr__": lambda self: f"Dong({self.ma})"})
print(Dong(), Dong.__mro__)
