"""Kiểm tra kịch bản end-to-end của Chương 26 (và kéo pytest chạy cả so_nho/tests)."""
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "chay_so_nho_end_to_end.py"


def test_kich_ban_end_to_end() -> None:
    r = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True,
                       encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stderr
    out = r.stdout
    assert '{"inserted": 3, "duplicates": 0}' in out
    assert '{"inserted": 0, "duplicates": 3}' in out
    assert "đã hủy toàn bộ lượt nhập" in out
    assert "Tổng        : 255.000 VND" in out
    assert '"tong_vnd": 70000' in out
