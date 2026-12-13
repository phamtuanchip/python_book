"""Integration test: bộ nhập idempotent trên một file SQLite thật trong thư mục tạm."""
import sqlite3
from pathlib import Path

import pytest

from sqlite_nhap_idempotent import ConflictError, import_rows, open_db

ROWS = [("HM01", "A001", "2026-12-01", 45000), ("HM01", "A002", "2026-12-02", 25000)]


@pytest.fixture
def conn(tmp_path: Path):
    c = open_db(str(tmp_path / "test.sqlite3"))
    yield c
    c.close()


def total(conn: sqlite3.Connection) -> int:
    return conn.execute("SELECT coalesce(sum(amount_vnd), 0) FROM sales").fetchone()[0]


def test_chay_lai_khong_doi_ket_qua(conn) -> None:
    assert import_rows(conn, ROWS) == {"inserted": 2, "duplicates": 0}
    for _ in range(3):
        assert import_rows(conn, ROWS) == {"inserted": 0, "duplicates": 2}
    assert total(conn) == 70000


def test_xung_dot_khong_ghi_do(conn) -> None:
    import_rows(conn, ROWS)
    with pytest.raises(ConflictError, match="A002"):
        import_rows(conn, [("HM01", "A003", "2026-12-03", 1000),
                           ("HM01", "A002", "2026-12-02", 99999)])
    assert total(conn) == 70000  # A003 cũng bị rollback


def test_du_lieu_con_sau_khi_mo_lai(tmp_path: Path) -> None:
    path = str(tmp_path / "x.sqlite3")
    c = open_db(path)
    import_rows(c, ROWS)
    c.close()
    c = open_db(path)  # kết nối mới thấy dữ liệu đã commit
    assert total(c) == 70000
    c.close()
