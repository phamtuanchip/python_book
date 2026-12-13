"""Module nghiệp vụ nhỏ của Sổ nhỏ, là "đối tượng bị kiểm thử" của Chương 13.

Không chạy như ví dụ (tên bắt đầu bằng "_"); các file test và ví dụ import nó.
"""
import csv
import datetime as dt
import os
import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class GiaoDich:
    ma: str
    ngay: dt.date
    nhom: str
    so_tien: int  # VND, luôn là số nguyên đồng


_MAU_NGHIN = re.compile(r"\d{1,3}(?:\.\d{3})+")  # 1.250.000: dấu chấm đúng từng 3 chữ số


def parse_so_tien(text: str) -> int:
    """'45.000' hoặc '45000' -> 45000. Ném ValueError nếu không phải số tiền hợp lệ.

    '45000.00' hay '1250.50' bị TỪ CHỐI: dấu chấm không ở vị trí phân cách nghìn.
    """
    s = text.strip()
    if s.isdecimal():
        return int(s)
    if _MAU_NGHIN.fullmatch(s):
        return int(s.replace(".", ""))
    raise ValueError(f"số tiền không hợp lệ: {text!r}")


def parse_ngay(text: str) -> dt.date:
    """Nhận '2026-12-01' hoặc '01/12/2026'. Ngày 31/02 sẽ ném ValueError."""
    text = text.strip()
    if "/" in text:
        d, m, y = (int(p) for p in text.split("/"))
        return dt.date(y, m, d)
    return dt.date.fromisoformat(text)


def doc_giao_dich(path: Path) -> list[GiaoDich]:
    with path.open(encoding="utf-8", newline="") as f:
        return [
            GiaoDich(r["txn_id"], parse_ngay(r["sold_on"]), r["category"],
                     parse_so_tien(r["amount_vnd"]))
            for r in csv.DictReader(f)
        ]


def tong_theo_thang(gds: Iterable[GiaoDich]) -> dict[str, int]:
    tong: defaultdict[str, int] = defaultdict(int)
    for g in gds:
        tong[f"{g.ngay:%Y-%m}"] += g.so_tien
    return dict(sorted(tong.items()))


def dinh_dang_vnd(so: int) -> str:
    """70000 -> '70.000 đ' (đơn vị lấy từ biến môi trường SO_NHO_DON_VI nếu có)."""
    don_vi = os.environ.get("SO_NHO_DON_VI", "đ")
    return f"{so:,}".replace(",", ".") + f" {don_vi}"


def _hom_nay() -> dt.date:
    return dt.date.today()


def bao_cao(gds: Iterable[GiaoDich]) -> str:
    dong = [f"BÁO CÁO DOANH THU — lập ngày {_hom_nay():%d/%m/%Y}"]
    for thang, tong in tong_theo_thang(gds).items():
        dong.append(f"{thang}: {dinh_dang_vnd(tong):>12}")
    return "\n".join(dong) + "\n"


def tong_cac_cua_hang(client, ma_cua_hang: Iterable[int]) -> int:
    """Gọi API nội bộ của từng cửa hàng (client là đối tượng có .get_json(url))."""
    tong = 0
    for ma in ma_cua_hang:
        tong += client.get_json(f"/stores/{ma}/revenue")["total"]
    return tong
