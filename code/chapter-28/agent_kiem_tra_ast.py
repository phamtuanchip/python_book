"""Lớp phòng thủ thứ nhất: đọc cây cú pháp (AST) của code do AI sinh TRƯỚC khi chạy.

Ta duyệt cây bằng ast.NodeVisitor, chặn import ngoài danh sách cho phép,
chặn built-in nguy hiểm và mọi thuộc tính bắt đầu bằng "_".
Cuối file là hai đoạn code QUA ĐƯỢC kiểm tra nhưng vẫn có hại: AST không đủ.
"""
from _hop_cat_ch28 import check_source

SAMPLES: dict[str, str] = {
    "tính tổng (hợp lệ)": (
        "import csv\nfrom decimal import Decimal\n"
        "rows = [('A001', '45000'), ('A002', '25000')]\n"
        "print(sum(Decimal(v) for _, v in rows))\n"
    ),
    "đọc biến môi trường": "import os\nprint(os.environ)\n",
    "gọi lệnh hệ thống": "import subprocess\nsubprocess.run(['curl', 'http://x.invalid'])\n",
    "eval chuỗi": "print(eval('1+1'))\n",
    "leo thang qua dunder": "print(().__class__.__base__.__subclasses__())\n",
    "né bằng getattr": "f = getattr(__builtins__, 'open')\n",
    "import tương đối": "from . import secrets_of_app\n",
    # Hai đoạn dưới QUA được kiểm tra tĩnh:
    "vòng lặp vô hạn": "while True:\n    pass\n",
    "dunder giấu trong chuỗi": "print('{0.__class__.__mro__}'.format(1))\n",
}

for label, src in SAMPLES.items():
    violations = check_source(src)
    verdict = "CHO QUA" if not violations else "CHẶN"
    print(f"{verdict:8} | {label}")
    for v in violations:
        print(f"         |   dòng {v.line}: {v.message}")
