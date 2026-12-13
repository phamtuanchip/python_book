"""Vì sao đặt tên file là csv.py lại làm hỏng `import csv`?

Python tìm module theo thứ tự trong sys.path, và phần tử đầu tiên là thư
mục chứa script đang chạy. Ta dựng một thư mục tạm có file csv.py "tự
chế" rồi chạy một script nhỏ trong đó để thấy module chuẩn bị che khuất.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

PROBE = "import csv\nprint('csv lấy từ:', 'thư viện chuẩn' if hasattr(csv, 'DictReader') else 'file csv.py của tôi')\n"

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    (folder / "doc_bao_cao.py").write_text(PROBE, encoding="utf-8")

    def run(label: str, *flags: str) -> None:
        result = subprocess.run([sys.executable, *flags, "doc_bao_cao.py"], cwd=folder,
                                capture_output=True, text=True, encoding="utf-8")
        print(f"{label:<28} -> " + " / ".join(result.stdout.split("\n")).strip(" /"))

    run("Chưa có csv.py")
    (folder / "csv.py").write_text("print('Xin chào từ csv.py tự viết!')\n", encoding="utf-8")
    run("Thêm csv.py cạnh script")
    # -P (từ Python 3.11): không chèn thư mục script vào đầu sys.path.
    run("Thêm csv.py, chạy với -P", "-P")
