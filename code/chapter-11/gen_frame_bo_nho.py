"""Góc chuyên sâu: generator là một frame bị "đông lạnh".

Minh họa: vòng đời GEN_CREATED -> SUSPENDED -> RUNNING -> CLOSED qua
gi_frame; bytecode RETURN_GENERATOR/YIELD_VALUE; và chi phí bộ nhớ của
generator so với list, đo bằng sys.getsizeof và tracemalloc.
"""
import dis
import inspect
import sys
import tracemalloc


def doc_so_tien(n: int):
    da_doc = 0
    for i in range(n):
        da_doc += 1
        yield 1_000 * (i % 50)
    print("  (hết dữ liệu)")


g = doc_so_tien(3)
print("1.", inspect.getgeneratorstate(g), "| gi_frame có?", g.gi_frame is not None,
      "| dòng:", g.gi_frame.f_lineno - doc_so_tien.__code__.co_firstlineno)
next(g)
next(g)
print("2.", inspect.getgeneratorstate(g), "| gi_suspended:", g.gi_suspended,
      "| biến cục bộ:", {k: v for k, v in g.gi_frame.f_locals.items() if k != "n"})


def tu_nhin():
    yield inspect.getgeneratorstate(me)  # tự nhìn mình khi đang chạy


me = tu_nhin()
print("3.", next(me))
print("4. còn lại:", list(g))
print("5.", inspect.getgeneratorstate(g), "| gi_frame:", g.gi_frame)

print("cờ CO_GENERATOR:", bool(doc_so_tien.__code__.co_flags & inspect.CO_GENERATOR))
print("bytecode:", [i.opname for i in dis.get_instructions(doc_so_tien)
                    if i.opname in {"RETURN_GENERATOR", "YIELD_VALUE", "RESUME"}])

# Kích thước: generator cố định, list tỉ lệ với n
N = 1_000_000
print("getsizeof generator (n bất kỳ):", sys.getsizeof(doc_so_tien(10)), sys.getsizeof(doc_so_tien(N)))
print(f"getsizeof list {N:_} phần tử: {sys.getsizeof(list(range(N))) // 1024:_} KiB (chỉ mảng con trỏ)")


def dinh_bo_nho(ham) -> int:
    tracemalloc.start()
    ham()
    _, dinh = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return dinh


dinh_list = dinh_bo_nho(lambda: sum([x * 3 for x in range(N)]))
dinh_gen = dinh_bo_nho(lambda: sum(x * 3 for x in range(N)))
print(f"đỉnh bộ nhớ sum([...]): ~{round(dinh_list / 2**20)} MiB")
print(f"đỉnh bộ nhớ sum(...)  : dưới 1 KiB? {dinh_gen < 1024}")
