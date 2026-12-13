"""Khi gõ `python`, trước dòng code đầu tiên của ta đã có bao nhiêu module?

Chạy các tiến trình con với những cờ khác nhau và đếm sys.modules.
-I: chế độ cô lập (bỏ biến môi trường PYTHON*, không thêm thư mục người dùng).
-S: không import module `site` (không có site-packages, không đọc .pth).
"""
import subprocess
import sys

COUNT = "import sys; print(len(sys.modules))"


def modules_loaded(*flags: str, code: str = COUNT) -> int:
    out = subprocess.run([sys.executable, *flags, "-c", code],
                         capture_output=True, text=True, check=True)
    return int(out.stdout)


base = modules_loaded("-I")
no_site = modules_loaded("-I", "-S")
with_csv = modules_loaded("-I", code="import csv, sys; print(len(sys.modules))")

print(f"python -I            : {base} module đã nạp sẵn")
print(f"python -I -S         : {no_site} module (bỏ site)")
print(f"python -I + import csv: thêm {with_csv - base} module")
HAS_SITE_PACKAGES = "import sys; print(int(any('site-packages' in p for p in sys.path)))"
print("site-packages trong sys.path khi có site :", modules_loaded("-I", code=HAS_SITE_PACKAGES) == 1)
print("site-packages trong sys.path khi dùng -S :", modules_loaded("-I", "-S", code=HAS_SITE_PACKAGES) == 1)
