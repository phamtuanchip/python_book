"""Package: thư mục có __init__.py; import tương đối; __all__; chạy gói bằng python -m."""
import subprocess
import sys
from pathlib import Path

import sonho_mini
from sonho_mini import doc_tep
from sonho_mini.tien import dinh_dang, tong_tien

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"

print("1) Gói và module con")
print("   sonho_mini.__version__ =", sonho_mini.__version__)
print("   __path__ (gói mới có):", [Path(p).name for p in sonho_mini.__path__])
print("   doc_tep.__name__ =", doc_tep.__name__, "| __package__ =", doc_tep.__package__)
print("   các module con đã vào sys.modules:", sorted(m for m in sys.modules if m.startswith("sonho_mini")))

print("\n2) Dùng API công khai")
dong = sonho_mini.doc_giao_dich(DATA, thang="2026-12")
print("   tháng 12/2026:", dinh_dang(tong_tien(d["amount_vnd"] for d in dong)))

print("\n3) from sonho_mini import * chỉ lấy tên trong __all__")
khong_gian: dict = {}
exec("from sonho_mini import *", khong_gian)
print("   ", sorted(k for k in khong_gian if not k.startswith("__")))

print("\n4) python -m sonho_mini: chạy __main__.py của gói")
for doi_so in [[], ["2027-01"]]:
    kq = subprocess.run([sys.executable, "-m", "sonho_mini", *doi_so],
                        capture_output=True, text=True, encoding="utf-8")
    print("   ", kq.stdout.strip())

print("\n5) Import tương đối chỉ có nghĩa bên trong một gói")
kq = subprocess.run([sys.executable, "sonho_mini/doc_tep.py"], capture_output=True, text=True,
                    encoding="utf-8")
print("   chạy thẳng sonho_mini/doc_tep.py ->", kq.stderr.strip().splitlines()[-1])
