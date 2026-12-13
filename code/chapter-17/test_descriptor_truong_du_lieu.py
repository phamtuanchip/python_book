"""Test cho descriptor ở Chương 17."""
from decimal import Decimal

import pytest

from _truong_du_lieu import SoLuong, SoTienVND


class Dong:
    tien = SoTienVND()
    sl = SoLuong()


def test_moi_instance_du_lieu_rieng():
    a, b = Dong(), Dong()
    a.tien, b.tien = 1000, "2000"
    assert (a.tien, b.tien) == (Decimal(1000), Decimal(2000))


@pytest.mark.parametrize("gia_tri", ["-1", "1.5"])
def test_tu_choi_so_tien_sai(gia_tri):
    with pytest.raises(ValueError):
        Dong().tien = gia_tri


def test_tu_choi_float():
    with pytest.raises(TypeError):
        Dong().tien = 0.1


@pytest.mark.parametrize("gia_tri", [0, True, "3"])
def test_so_luong(gia_tri):
    with pytest.raises(ValueError):
        Dong().sl = gia_tri


def test_set_name_ghi_ten():
    assert Dong.__dict__["tien"].ten == "tien"
