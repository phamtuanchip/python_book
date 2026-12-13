"""Góc chuyên sâu: CLI khởi động chậm vì import, và `lazy import` (từ Python 3.15, PEP 810).

Mỗi phép đo chạy trong một tiến trình Python mới để sys.modules sạch. Ta đếm số module
mà một câu import kéo theo, rồi xem `lazy import` hoãn việc nạp tới lần dùng đầu tiên.
Cuối cùng soi metadata của một gói đã cài thật (pytest) để thấy entry point nằm ở đâu.
"""
import subprocess
import sys
from importlib.metadata import distribution

PROBE = """
import sys
before = set(sys.modules)
{stmt}
print(len(set(sys.modules) - before))
"""


def new_modules(stmt: str) -> int:
    out = subprocess.run([sys.executable, "-I", "-c", PROBE.format(stmt=stmt)],
                         capture_output=True, text=True, check=True).stdout
    return int(out)


for stmt in ["import argparse", "import csv, json", "import sqlite3", "import wsgiref.simple_server"]:
    print(f"{stmt:<32} nạp thêm {new_modules(stmt):>3} module")

LAZY = """
import sys
lazy import sqlite3
print("sau 'lazy import':", "sqlite3" in sys.modules, type(globals()["sqlite3"]).__name__)
sqlite3.connect(":memory:").close()
print("sau lần dùng đầu  :", "sqlite3" in sys.modules, type(globals()["sqlite3"]).__name__)
"""
print(subprocess.run([sys.executable, "-I", "-c", LAZY], capture_output=True, text=True,
                     check=True).stdout, end="")

dist = distribution("pytest")
scripts = sorted(ep.name + " = " + ep.value for ep in dist.entry_points
                 if ep.group == "console_scripts")
print("pytest", dist.version, "khai báo console_scripts:", scripts)
print("dist-info có các file:", sorted(f.name for f in dist.files if ".dist-info/" in f.as_posix()))
