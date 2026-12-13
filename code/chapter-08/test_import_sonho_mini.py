"""Kiểm thử gói sonho_mini của chương 8."""
from decimal import Decimal
from pathlib import Path

import pytest

import sonho_mini
from sonho_mini.__main__ import main
from sonho_mini.doc_tep import tong_thang
from sonho_mini.tien import _lam_tron, dinh_dang, tong_tien

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"


def test_api_cong_khai_khop_all() -> None:
    assert set(sonho_mini.__all__) == {"doc_giao_dich", "tong_tien", "dinh_dang"}
    assert all(hasattr(sonho_mini, ten) for ten in sonho_mini.__all__)


@pytest.mark.parametrize(("thang", "mong_doi"), [("2026-12", "70.000 đ"), ("2027-01", "30.000 đ"),
                                                 ("2025-01", "0 đ")])
def test_tong_thang(thang: str, mong_doi: str) -> None:
    assert tong_thang(DATA, thang) == mong_doi


def test_tien() -> None:
    assert tong_tien(["45000", 25000, Decimal("0.4")]) == Decimal("70000.4")
    assert _lam_tron(Decimal("70000.4")) == Decimal(70000)
    assert dinh_dang(Decimal(1250000)) == "1.250.000 đ"


def test_main_in_ra(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["2026-12"]) == 0
    assert "70.000 đ" in capsys.readouterr().out
