"""Giao diện dòng lệnh: hai lệnh con `tong` và `kiem-tra`.

Quy ước: kết quả ra stdout, thông báo lỗi ra stderr; mã thoát 0 = thành công,
1 = dữ liệu có lỗi, 2 = gọi sai cú pháp (argparse tự dùng mã 2).
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

from tong_hop_doanh_thu import __version__


def _read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def cmd_tong(args: argparse.Namespace) -> int:
    totals: dict[str, int] = defaultdict(int)
    for row in _read(args.file):
        if args.thang is None or row["sold_on"].startswith(args.thang + "-"):
            totals[row["category"]] += int(row["amount_vnd"])
    for category, amount in sorted(totals.items()):
        print(f"{category}\t{amount}")
    print(f"TỔNG\t{sum(totals.values())}")
    return 0


def cmd_kiem_tra(args: argparse.Namespace) -> int:
    errors = 0
    for line, row in enumerate(_read(args.file), start=2):
        if not row["amount_vnd"].isdigit():
            print(f"{args.file.name}:{line}: số tiền không hợp lệ {row['amount_vnd']!r}",
                  file=sys.stderr)
            errors += 1
    print(f"{errors} lỗi")
    return 1 if errors else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tong-hop-doanh-thu",
                                     description="Cộng doanh thu từ CSV bán hàng.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="lenh", required=True, metavar="LỆNH")
    p_tong = sub.add_parser("tong", help="cộng doanh thu theo hạng mục")
    p_tong.add_argument("file", type=Path)
    p_tong.add_argument("--thang", metavar="YYYY-MM", help="chỉ tính một tháng")
    p_tong.set_defaults(func=cmd_tong)
    p_kt = sub.add_parser("kiem-tra", help="kiểm tra cột số tiền")
    p_kt.add_argument("file", type=Path)
    p_kt.set_defaults(func=cmd_kiem_tra)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        print(f"lỗi: không mở được {exc.filename}", file=sys.stderr)
        return 1
