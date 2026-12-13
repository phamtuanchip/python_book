"""Cho src/ vào sys.path để test chạy được mà không cần cài gói (src layout)."""
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

HEADER = "txn_id,sold_on,category,amount_vnd\n"
BASE = 'A001,2026-12-01,Sách,45000\nA002,2026-12-02,"Vở, bút",25000\nA003,2027-01-01,Sách,30000\n'


@pytest.fixture
def make_csv(tmp_path: Path):
    """Ghi một file CSV tạm với header chuẩn; trả về đường dẫn."""
    counter = iter(range(1000))

    def _make(body: str = BASE, *, header: str = HEADER, encoding: str = "utf-8") -> Path:
        path = tmp_path / f"ban_hang_{next(counter)}.csv"
        path.write_bytes((header + body).encode(encoding))
        return path

    return _make


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "so_nho.sqlite3"
