"""Kiểm thử nhỏ cho GiaoDich dạng dataclass (xem Chương 13 về pytest)."""
from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from lop_dataclass_enum import BaoCaoThang, GiaoDich, NhomHang


def test_so_tien_am_bi_tu_choi():
    with pytest.raises(ValueError, match="số tiền âm"):
        GiaoDich(date(2026, 12, 1), "X", NhomHang.SACH, -1)


def test_khong_sua_duoc_sau_khi_tao():
    g = GiaoDich(date(2026, 12, 1), "A001", NhomHang.SACH, 45_000)
    with pytest.raises(FrozenInstanceError):
        g.so_tien = 0  # type: ignore[misc]


def test_tong_thang_12_khop_sales_csv():
    bc = BaoCaoThang("2026-12", [
        GiaoDich(date(2026, 12, 1), "A001", NhomHang.SACH, 45_000),
        GiaoDich(date(2026, 12, 2), "A002", NhomHang.VO_BUT, 25_000),
    ])
    assert bc.tong == 70_000
