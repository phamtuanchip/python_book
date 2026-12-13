"""Soi cấu trúc gói so_nho: cây thư mục, số dòng, và đồ thị import giữa các module.

Đọc mã nguồn bằng ast (không chạy nó) để kiểm một quy tắc kiến trúc: tầng dưới
(mo_hinh) không được import tầng trên (cli, api), và không có vòng import.
"""
import ast
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "so_nho"
PKG = ROOT / "src" / "so_nho"

print("so_nho/")
files = [p for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
for path in sorted(files, key=lambda p: p.relative_to(ROOT).as_posix()):  # thứ tự như nhau trên mọi HĐH
    rel = path.relative_to(ROOT).as_posix()
    lines = len(path.read_text(encoding="utf-8").splitlines())
    print(f"  {rel:<38} {lines:>4} dòng")

graph: dict[str, set[str]] = {}
for path in sorted(PKG.glob("*.py")):
    module = path.stem
    deps: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("so_nho"):
            deps.add(node.module.removeprefix("so_nho").lstrip(".") or "__init__")
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("so_nho."):
                    deps.add(alias.name.removeprefix("so_nho."))
    graph[module] = deps - {module}

print("\nModule -> module trong gói mà nó import:")
for module, deps in graph.items():
    print(f"  {module:<10} -> {', '.join(sorted(deps)) or '(không)'}")

try:
    order = list(TopologicalSorter(graph).static_order())
    print("\nThứ tự từ tầng thấp lên cao:", " < ".join(order))
except CycleError as exc:
    print("Có vòng import:", exc.args[1])

assert not graph["mo_hinh"], "mo_hinh phải không phụ thuộc gì"
print("Quy tắc 'mo_hinh không import ai' được giữ:", not graph["mo_hinh"])
