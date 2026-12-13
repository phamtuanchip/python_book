"""Tối ưu không được làm sai: ba phiên bản báo cáo phải cho cùng kết quả."""
from __future__ import annotations

import pytest

from _bao_cao_hoa_mai import bao_cao_cham, bao_cao_nhanh, bao_cao_numpy, sang_cot, sinh_du_lieu


@pytest.mark.parametrize("n, seed", [(0, 1), (1, 1), (500, 7), (3_000, 2026)])
def test_ba_phien_ban_khop_nhau(n: int, seed: int) -> None:
    dong = sinh_du_lieu(n, seed)
    mong_doi = bao_cao_cham(dong)
    assert bao_cao_nhanh(dong) == mong_doi
    assert bao_cao_numpy(*sang_cot(dong)) == mong_doi


def test_dong_trung_chi_tinh_mot_lan() -> None:
    d = "GD0000001,5,2026-09-03,SP0001,2,3500"
    assert bao_cao_nhanh([d, d, d]) == {(5, "2026-09-03"): 7_000}
