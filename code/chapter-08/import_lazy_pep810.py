"""lazy import (từ Python 3.15, PEP 810): trì hoãn việc nạp module tới lần dùng đầu tiên."""
import subprocess
import sys

lazy import _kho_nang
lazy from json import dumps

print("1) Sau 'lazy import', module CHƯA được nạp:")
print("   '_kho_nang' in sys.modules:", "_kho_nang" in sys.modules)
print("   '_kho_nang' in sys.lazy_modules:", "_kho_nang" in sys.lazy_modules)
print("   chế độ hiện tại sys.get_lazy_imports():", sys.get_lazy_imports())

print("\n2) Lần đầu dùng tên -> nạp thật (reify), rồi như import thường:")
print("   số mặt hàng:", len(_kho_nang.BANG_GIA))
print("   '_kho_nang' in sys.modules:", "_kho_nang" in sys.modules)
print("   dumps (lazy from):", dumps({"ma": "A001", "tien": 45000}))

print("\n3) Chỉ được dùng ở cấp module, ngoài try/except, không có dạng *:")
for ma in ["def f():\n    lazy import os", "try:\n    lazy import os\nexcept ImportError:\n    pass",
           "lazy from os import *", "lazy = 3  # 'lazy' là soft keyword, vẫn đặt tên biến được"]:
    try:
        compile(ma, "<thu>", "exec")
        print(f"   OK          : {ma.splitlines()[0]}")
    except SyntaxError as loi:
        print(f"   SyntaxError : {loi.msg}")

print("\n4) Đo ở tiến trình con: import 5 module chuẩn rồi KHÔNG dùng tới")
NAP = "asyncio, http.client, email.message, argparse, decimal"
MA = "import sys, time\nt = time.perf_counter()\n{lenh} {nap}\nprint(len(sys.modules), time.perf_counter() - t)\n"


def do(lenh: str, *co: str) -> tuple[int, float]:
    ket_qua = []
    for _ in range(5):
        r = subprocess.run([sys.executable, *co, "-c", MA.format(lenh=lenh, nap=NAP)],
                           capture_output=True, text=True, check=True)
        so_module, giay = r.stdout.split()
        ket_qua.append((int(so_module), float(giay)))
    return ket_qua[0][0], min(g for _, g in ket_qua)


m_thuong, t_thuong = do("import")
m_luoi, t_luoi = do("lazy import")
m_all, t_all = do("import", "-X", "lazy_imports=all")
print(f"   import thường            : {m_thuong - m_luoi:+} module so với lazy")
print(f"   lazy import              : nhanh hơn {'trên 10 lần' if t_thuong / t_luoi > 10 else 'dưới 10 lần'}")
print(f"   -X lazy_imports=all      : số module giống lazy import? {m_all == m_luoi}")
