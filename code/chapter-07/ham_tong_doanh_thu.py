"""Tách script thành hàm: tham số vị trí, từ khóa, mặc định, *args, **kwargs,
tham số chỉ-vị-trí (/) và chỉ-từ-khóa (*).
"""
import csv
from collections.abc import Iterable
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"


def doc_giao_dich(duong_dan: Path, /, *, ma_hoa: str = "utf-8") -> list[dict[str, str]]:
    """duong_dan chỉ truyền theo vị trí; ma_hoa bắt buộc ghi tên."""
    with duong_dan.open(encoding=ma_hoa, newline="") as f:
        return list(csv.DictReader(f))


def tong_doanh_thu(giao_dich: Iterable[dict[str, str]], *, thang: str | None = None,
                   nhom: str | None = None) -> Decimal:
    """Cộng amount_vnd, có thể lọc theo tháng 'YYYY-MM' và nhóm hàng."""
    tong = Decimal(0)
    for gd in giao_dich:
        if thang is not None and not gd["sold_on"].startswith(thang):
            continue
        if nhom is not None and gd["category"] != nhom:
            continue
        tong += Decimal(gd["amount_vnd"])
    return tong


def cong_nhieu(*so_tien: int | Decimal) -> Decimal:
    """*args: nhận bao nhiêu đối số vị trí cũng được, gói thành tuple."""
    return sum((Decimal(x) for x in so_tien), Decimal(0))


def dinh_dang(so: Decimal, **tuy_chon: str) -> str:
    """**kwargs: gom đối số từ khóa lạ vào dict."""
    don_vi = tuy_chon.get("don_vi", "đ")
    return f"{so:,} {don_vi}".replace(",", tuy_chon.get("ngan_cach", ","))


if __name__ == "__main__":
    ds = doc_giao_dich(DATA)
    print("Tổng tất cả:     ", dinh_dang(tong_doanh_thu(ds)))
    print("Tháng 12/2026:   ", dinh_dang(tong_doanh_thu(ds, thang="2026-12"), ngan_cach="."))
    print("Sách, mọi tháng: ", dinh_dang(tong_doanh_thu(ds, nhom="Sách"), don_vi="VND"))
    print("cong_nhieu(...): ", cong_nhieu(45_000, 25_000, Decimal("30000")))

    bo_loc = {"thang": "2026-12", "nhom": "Sách"}
    print("Mở gói dict làm đối số:", tong_doanh_thu(ds, **bo_loc))

    for goi_sai in ("tong_doanh_thu(ds, '2026-12')", "doc_giao_dich(duong_dan=DATA)"):
        try:
            eval(goi_sai)
        except TypeError as loi:
            print(f"{goi_sai} -> TypeError: {loi}")
