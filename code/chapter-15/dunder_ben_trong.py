"""Bên dưới data model: tra cứu dunder trên KIỂU, BINARY_OP, thứ tự __add__/__radd__,
và chi phí len(x) so với x.__len__()."""
import dis
import timeit


class Hop:
    def __len__(self) -> int:
        return 3


h = Hop()
h.__len__ = lambda: 99                 # gắn vào instance
print("1. len(h) =", len(h), "| h.__len__() =", h.__len__(),
      "-> len() tra trên type(h), bỏ qua instance")

print("2. Bytecode của a + b và len(x):")
for ins in dis.get_instructions(compile("a + b; len(x); x[0]", "<demo>", "exec")):
    if ins.opname.startswith(("BINARY", "CALL", "LOAD_NAME")):
        print(f"   {ins.opname:<14} {ins.argrepr}")


class Trai:
    def __add__(self, o):
        return NotImplemented


class Phai:
    def __radd__(self, o):
        return "Phai.__radd__"


class PhaiCon(Trai):
    def __radd__(self, o):
        return "PhaiCon.__radd__ (lớp con được ưu tiên)"

    def __add__(self, o):
        return "PhaiCon.__add__"


print("3. Trai() + Phai()   ->", Trai() + Phai())
print("   Trai() + PhaiCon() ->", Trai() + PhaiCon())

xs = list(range(10))
n = 200_000
t_len = min(timeit.repeat("len(xs)", globals=globals(), number=n, repeat=5))
t_dunder = min(timeit.repeat("xs.__len__()", globals=globals(), number=n, repeat=5))
t_hop = min(timeit.repeat("len(h)", globals=globals(), number=n, repeat=5))
print("4. len(xs) nhanh hơn xs.__len__():", t_len * 1.2 < t_dunder)
print("   len(h) (h là lớp Python) chậm hơn len(xs):", t_hop > t_len * 1.5)


def cong(a, b):
    return a + b


class Tien:
    def __init__(self, d: int) -> None:
        self.d = d

    def __add__(self, o: "Tien") -> "Tien":
        return Tien(self.d + o.d)


def cong_tien(a, b):
    return a + b


for _ in range(100):                     # "làm nóng" để trình thông dịch chuyên biệt hóa
    cong(1, 2)
    cong_tien(Tien(1), Tien(2))
for ham in (cong, cong_tien):
    op = [i.opname for i in dis.get_instructions(ham, adaptive=True) if "BINARY" in i.opname]
    print(f"5. sau 100 lần gọi, {ham.__name__}: {op[0]}")
print("6. Slot C của list:", type(list.__len__).__name__, "| của Hop:",
      type(Hop.__len__).__name__)
