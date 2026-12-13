"""pytest viết lại câu lệnh assert để báo lỗi chi tiết — xem nó báo gì khi test sai.

Ví dụ tạo một file test tạm có hai test cố ý sai, chạy pytest trong tiến trình con,
rồi in phần báo lỗi (đã bỏ đường dẫn tạm và thời gian chạy).
"""
import re
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

TEST_SAI = textwrap.dedent('''
    def tong_thang(dong):
        return {"2026-12": sum(dong)}

    def test_tong_so():
        doanh_thu = [45000, 25000]
        assert sum(doanh_thu) == 75000

    def test_tong_dict():
        assert tong_thang([45000, 25000]) == {"2026-12": 70000, "2027-01": 30000}
''')

with tempfile.TemporaryDirectory() as d:
    (Path(d) / "test_tam_ch13.py").write_text(TEST_SAI, encoding="utf-8")
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short",
         "test_tam_ch13.py"],
        cwd=d, capture_output=True, text=True, encoding="utf-8",
    )

out = re.sub(r"in \d+\.\d+s", "in <thời gian>s", r.stdout)
print(out.rstrip())
print("exit code của pytest:", r.returncode)
