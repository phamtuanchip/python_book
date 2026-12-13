"""Các hàm về tiền: luôn dùng Decimal, không dùng float."""
from collections.abc import Iterable
from decimal import Decimal


def tong_tien(cac_so: Iterable[str | int | Decimal]) -> Decimal:
    return sum((Decimal(x) for x in cac_so), Decimal(0))


def dinh_dang(so: Decimal) -> str:
    """45000 -> '45.000 đ' (dấu chấm ngăn cách hàng nghìn kiểu Việt Nam)."""
    return f"{so:,} đ".replace(",", ".")


def _lam_tron(so: Decimal) -> Decimal:
    """Hàm nội bộ: dấu gạch dưới báo 'đừng dùng từ bên ngoài'."""
    return so.quantize(Decimal(1))
