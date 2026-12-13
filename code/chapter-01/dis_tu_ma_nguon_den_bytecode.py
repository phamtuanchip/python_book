"""Một dòng Python đi qua những bước nào trước khi chạy?

mã nguồn -> token -> cây cú pháp (AST) -> bytecode -> vòng lặp thông dịch.
Ta xem ba chặng giữa cho đúng một biểu thức `total + amount`.
"""
import ast
import dis
import io
import tokenize

source = "total = total + amount\n"

print("1) Token:")
for tok in tokenize.generate_tokens(io.StringIO(source).readline):
    if tok.type not in (tokenize.NEWLINE, tokenize.ENDMARKER):
        print(f"   {tokenize.tok_name[tok.type]:<7} {tok.string!r}")

print("2) AST:")
print("  ", ast.dump(ast.parse(source).body[0]))

print("3) Bytecode của hàm cộng dồn:")


def add(total: int, amount: int) -> int:
    total = total + amount
    return total


for ins in dis.get_instructions(add):
    if ins.opname in ("RESUME", "NOT_TAKEN"):
        continue
    print(f"   {ins.opname:<22} {ins.argrepr}")
