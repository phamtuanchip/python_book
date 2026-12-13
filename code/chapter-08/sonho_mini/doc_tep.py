"""Đọc tệp giao dịch CSV."""
import csv
from pathlib import Path

from . import tien  # import tương đối: module anh em trong cùng gói


def doc_giao_dich(duong_dan: Path, thang: str | None = None) -> list[dict[str, str]]:
    with duong_dan.open(encoding="utf-8", newline="") as f:
        dong = list(csv.DictReader(f))
    if thang is not None:
        dong = [d for d in dong if d["sold_on"].startswith(thang)]
    return dong


def tong_thang(duong_dan: Path, thang: str) -> str:
    return tien.dinh_dang(tien.tong_tien(d["amount_vnd"] for d in doc_giao_dich(duong_dan, thang)))
