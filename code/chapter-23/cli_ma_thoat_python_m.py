"""Chạy gói như người dùng thật: tiến trình con `python -m tong_hop_doanh_thu`.

Quan sát ba kênh mà mọi CLI giao tiếp với thế giới: stdout, stderr và mã thoát.
Cron, CI hay script khác chỉ nhìn vào mã thoát để biết lệnh thành công hay không.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "tong_hop_doanh_thu" / "src"
SALES = HERE.parent / "data" / "sales.csv"
env = dict(os.environ, PYTHONPATH=str(SRC), PYTHONUTF8="1")


def run(*args: str, tmp: str = "") -> None:
    shown = " ".join(Path(a).name if os.sep in a or "/" in a else a for a in args)
    print(f"$ python -m tong_hop_doanh_thu {shown}")
    r = subprocess.run([sys.executable, "-m", "tong_hop_doanh_thu", *args],
                       capture_output=True, text=True, encoding="utf-8", env=env)
    for line in r.stdout.splitlines():
        print("  [stdout]", line)
    for line in r.stderr.splitlines():
        print("  [stderr]", line.replace(tmp + os.sep, "<thư mục tạm>/") if tmp else line)
    print("  mã thoát:", r.returncode)


with tempfile.TemporaryDirectory() as tmp:
    broken = Path(tmp) / "hm17.csv"
    broken.write_text("txn_id,sold_on,category,amount_vnd\n"
                      "B001,2026-12-03,Sách,45.000\nB002,2026-12-03,Bút,12000\n",
                      encoding="utf-8")
    run("--version")
    run("tong", str(SALES))
    run("kiem-tra", str(broken))
    run("tong", str(Path(tmp) / "khong_co.csv"), tmp=tmp)
    run("xoa-het")
