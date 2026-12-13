"""Kiểm thử quy tắc tiền tệ của chương 3 (chạy bằng pytest)."""
from decimal import ROUND_HALF_EVEN, Decimal

from tien_bang_decimal import sum_decimal, sum_float, vat


def test_float_drifts_but_decimal_does_not() -> None:
    assert sum_float(10) != 1.0
    assert sum_decimal(10) == Decimal("1.0")


def test_vat_rounds_half_up_by_default() -> None:
    assert vat(Decimal("70000")) == Decimal("5600")
    assert vat(Decimal("31245"), "0.10") == Decimal("3125")


def test_half_even_differs_on_exact_half() -> None:
    # 31.245 x 10% = 3.124,5 đồng: HALF_UP -> 3125, HALF_EVEN -> 3124 (số chẵn)
    assert vat(Decimal("31245"), "0.10", ROUND_HALF_EVEN) == Decimal("3124")
    assert vat(Decimal("31255"), "0.10", ROUND_HALF_EVEN) == Decimal("3126")
