"""Lớp phòng thủ thứ hai: chạy code trong tiến trình con `python -I` có giới hạn.

- `-I` (isolated mode): bỏ qua biến môi trường PYTHON*, không thêm thư mục script
  và site-packages của người dùng vào sys.path.
- Thư mục tạm riêng làm cwd; env gần như rỗng (không lộ API key của tiến trình cha).
- timeout: vòng lặp vô hạn bị giết; output dài bị cắt.
- Trên Unix thêm giới hạn CPU/bộ nhớ/kích thước file bằng module `resource`.
"""
from _hop_cat_ch28 import run_isolated

CASES = {
    "tính tổng": "print(sum([45_000, 25_000]))",
    "ném ngoại lệ": "print(1 / 0)",
    "vòng lặp vô hạn": "while True:\n    pass",
    "in quá nhiều": "for i in range(100_000):\n    print('dòng', i)",
    "tìm API key": "import os\nprint(sorted(k for k in os.environ if 'KEY' in k))",
    "cwd ở đâu": "import pathlib\nprint(pathlib.Path.cwd().name.startswith('tro_ly_'))",
    "-I có tác dụng": "import sys\nprint(sys.flags.isolated, sys.flags.ignore_environment)",
}

for label, code in CASES.items():
    r = run_isolated(code, timeout=2.0, max_output=60)
    out = r.stdout.strip().replace("\n", " ⏎ ")
    print(f"{label:16} -> {r.status:7} | {out or r.stderr_tail}")
