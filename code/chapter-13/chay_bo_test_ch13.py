"""Chạy bộ test test_bao_cao_ch13.py bằng pytest.main() và in danh sách test (-v).

Dùng để xem tên các test do parametrize sinh ra. Thời gian chạy được che đi.
"""
import contextlib
import io
import re

import pytest

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    ma_thoat = pytest.main(["-o", "addopts=", "-v", "-p", "no:cacheprovider", "--no-header",
                            "test_bao_cao_ch13.py"])

for dong in buf.getvalue().splitlines():
    if "::" in dong or "passed" in dong or "failed" in dong:
        dong = re.sub(r"\s+\[\s*\d+%\]$", "", dong)
        print(re.sub(r"in \d+\.\d+s", "in <thời gian>s", dong).strip("= "))
print("pytest.main trả về:", int(ma_thoat))
