"""Kiểm thử tong_theo_thang với dữ liệu vàng code/data/sales.csv."""
import io

import pytest

from tep_csv_doanh_thu import DATA, tong_theo_thang


def test_sales_csv_thang_12_la_70000():
    with DATA.open(encoding="utf-8", newline="") as f:
        assert tong_theo_thang(f) == {"2026-12": 70_000, "2027-01": 30_000}


def test_dau_phay_trong_ngoac_kep_khong_tach_cot():
    du_lieu = 'txn_id,sold_on,category,amount_vnd\nX,2026-12-09,"Vở, bút",5000\n'
    assert tong_theo_thang(io.StringIO(du_lieu)) == {"2026-12": 5000}


def test_thieu_cot_bao_loi():
    with pytest.raises(ValueError, match="thiếu cột"):
        tong_theo_thang(io.StringIO("ma\nA\n"))
