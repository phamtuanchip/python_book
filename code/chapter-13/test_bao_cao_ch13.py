"""Bộ test pytest cho _bao_cao_ch13: fixture, parametrize, monkeypatch, mock, dữ liệu vàng."""
import datetime as dt
import os
from pathlib import Path
from unittest.mock import Mock

import pytest

import _bao_cao_ch13 as bc

VANG = Path(__file__).resolve().parent / "du_lieu_vang"


# --- parametrize: một hàm test, nhiều bộ dữ liệu ---------------------------
@pytest.mark.parametrize(
    ("van_ban", "mong_doi"),
    [("45000", 45000), ("45.000", 45000), (" 1.250.000 ", 1250000), ("0", 0)],
)
def test_parse_so_tien_hop_le(van_ban: str, mong_doi: int) -> None:
    assert bc.parse_so_tien(van_ban) == mong_doi


@pytest.mark.parametrize("van_ban", ["", "45000.00", "1250.50", "45,5", "-100", "1e3"])
def test_parse_so_tien_tu_choi(van_ban: str) -> None:
    with pytest.raises(ValueError, match="không hợp lệ"):
        bc.parse_so_tien(van_ban)


def test_ngay_31_thang_2_bi_tu_choi() -> None:
    # Sự cố "dòng 4.812 của cửa hàng số 17" — giờ thành một test hồi quy.
    with pytest.raises(ValueError, match="must be in range"):
        bc.parse_ngay("31/02/2026")


# --- fixture ------------------------------------------------------------------
def test_tong_thang_12_cua_file_mau(file_sales_mau: Path) -> None:
    tong = bc.tong_theo_thang(bc.doc_giao_dich(file_sales_mau))
    assert tong == {"2026-12": 70000, "2027-01": 30000}


def test_file_tam_qua_fixture_nha_may(file_csv_tam) -> None:
    p = file_csv_tam("B1,01/09/2026,Vở,12.000", "B2,2026-09-30,Bút,8000")
    assert bc.tong_theo_thang(bc.doc_giao_dich(p)) == {"2026-09": 20000}


# --- monkeypatch: thay thời gian và biến môi trường trong phạm vi một test ------
def test_don_vi_tu_bien_moi_truong(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SO_NHO_DON_VI", "VND")
    assert bc.dinh_dang_vnd(1250000) == "1.250.000 VND"


def test_bien_moi_truong_da_duoc_tra_lai() -> None:
    assert "SO_NHO_DON_VI" not in os.environ


# --- mock: thay API của 38 cửa hàng bằng đối tượng giả --------------------------
def test_tong_cac_cua_hang_goi_dung_url() -> None:
    client = Mock()
    client.get_json.side_effect = [{"total": 100}, {"total": 250}]
    assert bc.tong_cac_cua_hang(client, [1, 17]) == 350
    client.get_json.assert_called_with("/stores/17/revenue")
    assert client.get_json.call_count == 2


# --- dữ liệu vàng (golden file) ------------------------------------------------
def test_bao_cao_khop_du_lieu_vang(file_sales_mau: Path,
                                   monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bc, "_hom_nay", lambda: dt.date(2027, 1, 5))
    thuc_te = bc.bao_cao(bc.doc_giao_dich(file_sales_mau))
    vang = VANG / "bao_cao_sales.txt"
    if os.environ.get("CAP_NHAT_VANG") == "1":  # chủ động cập nhật khi đổi định dạng
        vang.write_text(thuc_te, encoding="utf-8", newline="\n")
    assert thuc_te == vang.read_text(encoding="utf-8")
