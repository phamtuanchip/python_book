"""Import vòng tròn: a import b, b import ngược a khi a mới chạy được một nửa.

Ví dụ ghi các module vào thư mục tạm và chạy bằng tiến trình con.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PHIEN_BAN = {
    "sai: from ... import ... ở đầu cả hai module": {
        "kho.py": "from bao_cao import in_bao_cao\nTON_KHO = {'vở': 40}\n",
        "bao_cao.py": "from kho import TON_KHO\ndef in_bao_cao():\n    print('   tồn kho:', TON_KHO)\n",
        "chay.py": "import kho\nimport bao_cao\nbao_cao.in_bao_cao()\n",
    },
    "đỡ hơn: import module, truy cập thuộc tính lúc gọi": {
        "kho.py": "import bao_cao\nTON_KHO = {'vở': 40}\n",
        "bao_cao.py": "import kho\ndef in_bao_cao():\n    print('   tồn kho:', kho.TON_KHO)\n",
        "chay.py": "import kho\nimport bao_cao\nbao_cao.in_bao_cao()\n",
    },
    "tốt nhất: tách phần dùng chung ra module thứ ba": {
        "du_lieu.py": "TON_KHO = {'vở': 40}\n",
        "kho.py": "from du_lieu import TON_KHO\nfrom bao_cao import in_bao_cao\n",
        "bao_cao.py": "from du_lieu import TON_KHO\ndef in_bao_cao():\n    print('   tồn kho:', TON_KHO)\n",
        "chay.py": "import kho\nimport bao_cao\nbao_cao.in_bao_cao()\n",
    },
}

for ten, cac_tep in PHIEN_BAN.items():
    print(f"* {ten}")
    with tempfile.TemporaryDirectory() as tmp:
        for ten_tep, noi_dung in cac_tep.items():
            (Path(tmp) / ten_tep).write_text(noi_dung, encoding="utf-8")
        kq = subprocess.run([sys.executable, "chay.py"], cwd=tmp, capture_output=True,
                            text=True, encoding="utf-8")
        print(kq.stdout, end="")
        if kq.returncode:
            loi = kq.stderr.strip().splitlines()[-1]
            print("  ", re.sub(r"'[^']*?([\w]+\.py)'", r"'<tmp>/\1'", loi))
