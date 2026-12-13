"""Bên dưới decorator và with: bytecode, thời điểm decorator chạy, và chi phí một lớp bọc."""
import dis
import functools
import inspect
import timeit

src_deco = '''
@deco
def f(): pass
'''
src_with = '''
with cm as x:
    pass
'''
for ten, src in (("decorator", src_deco), ("with", src_with)):
    print(f"== Bytecode {ten} ==")
    for ins in dis.get_instructions(compile(src, "<demo>", "exec")):
        if ins.opname not in ("RESUME", "CACHE", "NOP", "NOT_TAKEN"):
            arg = "<code object f>" if ins.argrepr.startswith("<code") else ins.argrepr
            print(f"   {ins.opname:<22} {arg}")

print("== Decorator chạy lúc NẠP module, không phải lúc gọi ==")
log: list[str] = []


def dang_ky(f):
    log.append(f"đăng ký {f.__name__}")
    return f


@dang_ky
def bao_cao_ngay() -> None: ...


log.append("module nạp xong")
print("  ", log)


def boc_trong(f):
    @functools.wraps(f)
    def boc(*a, **k):
        return f(*a, **k)
    return boc


def cong(a, b):
    return a + b


cong_1 = boc_trong(cong)
cong_3 = boc_trong(boc_trong(boc_trong(cong)))
n = 300_000
t0 = min(timeit.repeat("cong(1, 2)", globals=globals(), number=n, repeat=5))
t1 = min(timeit.repeat("cong_1(1, 2)", globals=globals(), number=n, repeat=5))
t3 = min(timeit.repeat("cong_3(1, 2)", globals=globals(), number=n, repeat=5))
print("== Chi phí lớp bọc (trên máy tác giả) ==")
print("   1 lớp bọc chậm hơn gọi trực tiếp:", t1 > t0 * 1.3)
print("   3 lớp bọc chậm hơn 1 lớp:", t3 > t1 * 1.5)
so_lop, g = 0, cong_3
while hasattr(g, "__wrapped__"):
    so_lop, g = so_lop + 1, g.__wrapped__
print("   cong_3 có", so_lop, "lớp __wrapped__; inspect.unwrap về đúng hàm gốc:",
      inspect.unwrap(cong_3) is cong)
