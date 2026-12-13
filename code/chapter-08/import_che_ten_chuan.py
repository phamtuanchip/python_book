"""Lỗi kinh điển: đặt tên tệp trùng module chuẩn (csv.py) làm "che" thư viện chuẩn.

Ví dụ dựng một thư mục tạm có csv.py của Lan và bao_cao.py, rồi chạy bằng
tiến trình con để thấy lỗi, gợi ý của Python 3.13+, và cách -P (Python 3.11) tránh nó.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CSV_CUA_LAN = '''"""Tệp nháp Lan đặt tên csv.py để thử đọc CSV."""
print("   (csv.py của Lan đang chạy!)")
'''
BAO_CAO = '''import csv
import io
dong = list(csv.DictReader(io.StringIO("ma,tien\\nA001,45000\\n")))
print("   đọc được:", dong)
'''


def chay(thu_muc: Path, *co: str) -> str:
    kq = subprocess.run([sys.executable, *co, "bao_cao.py"], cwd=thu_muc,
                        capture_output=True, text=True, encoding="utf-8")
    dong_loi = kq.stderr.strip().splitlines()
    # Bỏ đường dẫn thư mục tạm (khác nhau mỗi lần chạy, mỗi hệ điều hành).
    loi = re.sub(r"'[^']*?([\w]+\.py)'", r"'<tmp>/\1'", dong_loi[-1]) if dong_loi else ""
    return kq.stdout + (f"   {loi}\n" if loi else "")


with tempfile.TemporaryDirectory() as tmp:
    thu_muc = Path(tmp)
    (thu_muc / "bao_cao.py").write_text(BAO_CAO, encoding="utf-8")

    print("1) Chưa có csv.py: chạy bình thường")
    print(chay(thu_muc), end="")

    (thu_muc / "csv.py").write_text(CSV_CUA_LAN, encoding="utf-8")
    print("\n2) Có csv.py cạnh bao_cao.py: thư mục script đứng ĐẦU sys.path")
    print(chay(thu_muc), end="")

    print("\n3) python -P bao_cao.py: không chèn thư mục script vào sys.path")
    print(chay(thu_muc, "-P"), end="")
