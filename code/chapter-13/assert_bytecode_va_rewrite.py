"""Bên dưới assert: bytecode CPython, chế độ -O, và cách pytest viết lại cây AST."""
import ast
import dis
import subprocess
import sys

from _pytest.assertion.rewrite import rewrite_asserts


def kiem_tra(tong: int) -> None:
    assert tong == 70000, "lệch doanh thu"


print("== 1. Bytecode của một câu assert ==")
for ins in dis.get_instructions(kiem_tra):
    if ins.opname not in ("RESUME", "CACHE"):
        print(f"   {ins.opname:<22} {ins.argrepr}")

print("== 2. Với python -O, assert biến mất ==")
code = "assert 1 == 2, 'sai'; print('vẫn chạy tiếp, __debug__ =', __debug__)"
for co in ([], ["-O"]):
    r = subprocess.run([sys.executable, *co, "-c", code], capture_output=True, text=True)
    dong = (r.stdout or r.stderr.strip().splitlines()[-1]).strip()
    print(f"   python {' '.join(co) or '  '}: {dong}")

print("== 3. pytest viết lại assert thành gì ==")
src = "def test_tong():\n    tong = 45000 + 25000\n    assert tong == 75000\n"
cay = ast.parse(src)
rewrite_asserts(cay, src.encode())
moi = ast.unparse(cay)
for dong in moi.splitlines():
    print("   " + (dong if len(dong) <= 74 else dong[:71] + "..."))
print("   số nút AST: trước", sum(1 for _ in ast.walk(ast.parse(src))),
      "-> sau", sum(1 for _ in ast.walk(cay)))
