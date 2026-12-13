"""Kiểm thử hàm chuẩn hóa tên mặt hàng (chương 4)."""
import pytest

from chuan_hoa_unicode_tieng_viet import normalize_item_name


@pytest.mark.parametrize("raw", ["S\u00e1ch", "Sa\u0301ch", "  SÁCH ", "sa\u0301ch\t"])
def test_all_spellings_become_one_key(raw: str) -> None:
    assert normalize_item_name(raw) == "sách"


def test_inner_spaces_are_collapsed() -> None:
    assert normalize_item_name("Vở,   bút") == "vở, bút"


def test_result_is_nfc() -> None:
    assert len(normalize_item_name("Hie\u0323\u0302u")) == 4  # h, i, ệ, u
