"""Kiểm thử các hàm tính doanh thu của chương 7."""
from decimal import Decimal

import pytest

from ham_tong_doanh_thu import DATA, cong_nhieu, doc_giao_dich, tong_doanh_thu


@pytest.fixture
def ds() -> list[dict[str, str]]:
    return doc_giao_dich(DATA)


def test_thang_12_la_70000(ds: list[dict[str, str]]) -> None:
    assert tong_doanh_thu(ds, thang="2026-12") == Decimal(70_000)


def test_loc_ca_thang_va_nhom(ds: list[dict[str, str]]) -> None:
    assert tong_doanh_thu(ds, thang="2026-12", nhom="Sách") == Decimal(45_000)


def test_bo_loc_phai_ghi_ten(ds: list[dict[str, str]]) -> None:
    with pytest.raises(TypeError):
        tong_doanh_thu(ds, "2026-12")  # type: ignore[misc]


def test_cong_nhieu_khong_doi_so() -> None:
    assert cong_nhieu() == 0
