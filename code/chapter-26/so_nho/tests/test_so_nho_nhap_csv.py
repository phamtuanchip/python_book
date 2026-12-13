"""Hợp đồng của bộ đọc CSV: chấp nhận gì, từ chối gì, báo lỗi ở dòng nào."""
import codecs
import unicodedata
from datetime import date

import pytest

from so_nho.mo_hinh import InputError
from so_nho.nhap_csv import parse_csv


def test_doc_file_mau(make_csv) -> None:
    sales = parse_csv(make_csv(), "HM01")
    assert [s.txn_id for s in sales] == ["A001", "A002", "A003"]
    assert sales[1].category == "Vở, bút"  # dấu phẩy trong ngoặc kép
    assert sales[2].sold_on == date(2027, 1, 1)
    assert {s.store_id for s in sales} == {"HM01"}


def test_chap_nhan_bom_cua_excel(tmp_path) -> None:
    path = tmp_path / "bom.csv"
    path.write_bytes(codecs.BOM_UTF8 + "txn_id,sold_on,category,amount_vnd\nA,2026-12-01,Sách,1\n".encode())
    assert parse_csv(path, "HM01")[0].txn_id == "A"


def test_chuan_hoa_nfc(make_csv) -> None:
    nfd = unicodedata.normalize("NFD", "Sách")
    sale = parse_csv(make_csv(f"A,2026-12-01,{nfd},1\n"), "HM01")[0]
    assert sale.category == "Sách" and len(sale.category) == 4


@pytest.mark.parametrize("amount", ["", "0", "-3", "3.5", "45.000", "1000000001"])
def test_so_tien_sai(make_csv, amount: str) -> None:
    with pytest.raises(InputError, match="dòng 2"):
        parse_csv(make_csv(f"A,2026-12-10,Sách,{amount}\n"), "HM01")


@pytest.mark.parametrize("day", ["2026-02-31", "31/12/2026", "20261201", "2026-13-01"])
def test_ngay_sai(make_csv, day: str) -> None:
    with pytest.raises(InputError, match="ngày"):
        parse_csv(make_csv(f"A,{day},Sách,10\n"), "HM01")


@pytest.mark.parametrize("record", ["A,2026-12-10,Sách\n", "A,2026-12-10,Sách,10,thừa\n"])
def test_sai_so_cot(make_csv, record: str) -> None:
    with pytest.raises(InputError, match="cột"):
        parse_csv(make_csv(record), "HM01")


def test_header_sai_va_ma_lap(make_csv) -> None:
    with pytest.raises(InputError, match="header"):
        parse_csv(make_csv("A,B\n", header="ma,so_tien\n"), "HM01")
    with pytest.raises(InputError, match="lặp lại"):
        parse_csv(make_csv("A,2026-12-01,Sách,1\nA,2026-12-02,Sách,2\n"), "HM01")


def test_khong_phai_utf8_va_qua_lon(make_csv, tmp_path) -> None:
    with pytest.raises(InputError, match="UTF-8"):
        parse_csv(make_csv("A,2026-12-01,Sách,1\n", encoding="cp1258"), "HM01")
    big = tmp_path / "lon.csv"
    big.write_bytes(b"x" * 2_000_001)
    with pytest.raises(InputError, match="vượt quá"):
        parse_csv(big, "HM01")


@pytest.mark.parametrize("store", ["", "hm01", "HM 01", "HM01; DROP TABLE sales"])
def test_ma_cua_hang_sai(make_csv, store: str) -> None:
    with pytest.raises(InputError, match="cửa hàng"):
        parse_csv(make_csv(), store)
