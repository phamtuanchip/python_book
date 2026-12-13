"""Mình đang chạy Python nào, trong môi trường ảo nào?

Câu hỏi đầu tiên khi "máy em chạy được mà máy anh không chạy". So sánh
sys.prefix (môi trường đang dùng) với sys.base_prefix (bản Python gốc):
khác nhau nghĩa là ta đang ở trong một venv.
"""
import sys
import sysconfig
from pathlib import Path

in_venv = sys.prefix != sys.base_prefix
print("Phiên bản           :", sys.version.split()[0])
print("Đang trong venv     :", in_venv)
print("Tên thư mục venv    :", Path(sys.prefix).name if in_venv else "(không có)")

# pyvenv.cfg là "giấy khai sinh" của venv; chỉ in tên khóa, không in đường dẫn.
cfg = Path(sys.prefix) / "pyvenv.cfg"
if cfg.exists():
    keys = [line.split("=")[0].strip() for line in cfg.read_text().splitlines() if "=" in line]
    print("Khóa trong pyvenv.cfg:", ", ".join(sorted(keys)))

# Thư viện cài thêm nằm ở site-packages CỦA VENV, không phải của Python gốc.
purelib = Path(sysconfig.get_paths()["purelib"])
print("site-packages thuộc venv:", purelib.is_relative_to(sys.prefix))
print("numpy cài trong venv     :", (purelib / "numpy").is_dir())
