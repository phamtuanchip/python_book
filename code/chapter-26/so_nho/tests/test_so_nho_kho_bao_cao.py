"""Kho SQLite và báo cáo: idempotent, rollback khi xung đột, khoảng tháng nửa mở."""
import sqlite3

import pytest

from so_nho.bao_cao import month_bounds, monthly_report, unusual_days
from so_nho.kho import SCHEMA_VERSION, connect, import_sales
from so_nho.mo_hinh import ConflictError, InputError
from so_nho.nhap_csv import parse_csv


def test_nhap_hai_lan_khong_nhan_doi(make_csv, db_path) -> None:
    conn = connect(db_path)
    sales = parse_csv(make_csv(), "HM01")
    assert import_sales(conn, sales, b"x") == {"inserted": 3, "duplicates": 0}
    assert import_sales(conn, sales, b"x") == {"inserted": 0, "duplicates": 3}
    assert conn.execute("SELECT count(*) FROM imports").fetchone()[0] == 2
    assert monthly_report(conn, "2026-12")["tong_vnd"] == 70000
    conn.close()


def test_cung_ma_khac_cua_hang_la_hai_giao_dich(make_csv, db_path) -> None:
    conn = connect(db_path)
    import_sales(conn, parse_csv(make_csv(), "HM01"))
    assert import_sales(conn, parse_csv(make_csv(), "HM17"))["inserted"] == 3
    report = monthly_report(conn, "2026-12")
    assert report["theo_cua_hang"] == {"HM01": 70000, "HM17": 70000}
    assert monthly_report(conn, "2026-12", "HM17")["tong_vnd"] == 70000
    conn.close()


def test_xung_dot_huy_ca_luot(make_csv, db_path) -> None:
    conn = connect(db_path)
    import_sales(conn, parse_csv(make_csv(), "HM01"))
    edited = make_csv("NEW,2026-12-10,Sách,100\nA001,2026-12-01,Sách,1\n")
    with pytest.raises(ConflictError, match="A001"):
        import_sales(conn, parse_csv(edited, "HM01"))
    assert conn.execute("SELECT count(*) FROM sales WHERE txn_id = 'NEW'").fetchone()[0] == 0
    assert not conn.in_transaction
    conn.close()


def test_schema_co_phien_ban_va_strict(db_path) -> None:
    conn = connect(db_path)
    assert conn.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION
    assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    with pytest.raises(sqlite3.IntegrityError):  # STRICT: không nhét chuỗi vào cột INTEGER
        conn.execute("INSERT INTO sales VALUES ('HM01', 'X', '2026-12-01', 'Sách', 'nhiều')")
    conn.execute("PRAGMA user_version = 99")
    conn.close()
    with pytest.raises(InputError, match="v99"):
        connect(db_path)


def test_bao_cao_khi_chua_co_db_khong_tao_file(db_path) -> None:
    with pytest.raises(InputError, match="chưa có database"):
        connect(db_path, create=False)
    assert not db_path.exists()


@pytest.mark.parametrize(("month", "bounds"), [
    ("2026-12", ("2026-12-01", "2027-01-01")),
    ("2027-02", ("2027-02-01", "2027-03-01")),
])
def test_khoang_thang(month: str, bounds: tuple[str, str]) -> None:
    assert month_bounds(month) == bounds


@pytest.mark.parametrize("month", ["2026-1", "2026-00", "2026-13", "9999-12", "12/2026", ""])
def test_thang_sai(month: str) -> None:
    with pytest.raises(InputError):
        month_bounds(month)


def test_bat_thuong_tim_ra_ngay_nhap_thua_so_0(make_csv, db_path) -> None:
    conn = connect(db_path)
    for store, base in [("HM01", 1000), ("HM02", 2000), ("HM03", 1500)]:
        body = "".join(f"{store}D{d},2026-11-{d:02d},Sách,{base + d * 7 % 50}\n"
                       for d in range(1, 29))
        if store == "HM02":
            body = body.replace("HM02D14,2026-11-14,Sách,2048", "HM02D14,2026-11-14,Sách,20480")
        import_sales(conn, parse_csv(make_csv(body), store))
    found = unusual_days(conn, "2026-11")
    assert [(d["cua_hang"], d["ngay"]) for d in found if d["cua_hang"] == "HM02"] == [
        ("HM02", "2026-11-14")]
    conn.close()
