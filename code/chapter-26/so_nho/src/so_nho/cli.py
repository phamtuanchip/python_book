"""CLI `so-nho`: nhap | bao-cao | bat-thuong | phuc-vu.

stdout: kết quả (bảng hoặc JSON). stderr: lỗi. Mã thoát: 0 ổn, 1 lỗi dữ liệu, 2 sai cú pháp.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

from so_nho import __version__
from so_nho.mo_hinh import InputError

# lazy import (từ Python 3.15, PEP 810): module chỉ được nạp ở lần dùng đầu tiên,
# nên `so-nho --help` không phải trả giá nạp statistics, csv, hashlib hay phần API.
lazy import so_nho.api as api
lazy import so_nho.bao_cao as bao_cao
lazy import so_nho.kho as kho
lazy import so_nho.nhap_csv as nhap_csv


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="so-nho", description="Sổ nhỏ: nhập CSV và báo cáo doanh thu")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument("--db", type=Path, default=Path("so_nho.sqlite3"),
                   help="file SQLite (mặc định: %(default)s)")
    sub = p.add_subparsers(dest="lenh", required=True, metavar="LỆNH")

    nhap = sub.add_parser("nhap", help="nhập một file CSV của một cửa hàng")
    nhap.add_argument("csv_file", type=Path)
    nhap.add_argument("--cua-hang", required=True, metavar="MÃ")

    bc = sub.add_parser("bao-cao", help="báo cáo một tháng")
    bc.add_argument("thang", metavar="YYYY-MM")
    bc.add_argument("--cua-hang", metavar="MÃ")
    bc.add_argument("--json", action="store_true", help="in JSON thay vì bảng")

    bt = sub.add_parser("bat-thuong", help="liệt kê ngày doanh thu bất thường")
    bt.add_argument("thang", metavar="YYYY-MM")
    bt.add_argument("--nguong", type=float, default=3.5)

    pv = sub.add_parser("phuc-vu", help="chạy API chỉ đọc trên 127.0.0.1")
    pv.add_argument("--cong", type=int, default=8000)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        match args.lenh:
            case "nhap":
                if args.db.resolve() == args.csv_file.resolve():
                    raise InputError("file CSV và database phải là hai file khác nhau")
                sales = nhap_csv.parse_csv(args.csv_file, args.cua_hang)
                conn = kho.connect(args.db)
                try:
                    result = kho.import_sales(conn, sales, args.csv_file.read_bytes())
                finally:
                    conn.close()
                print(json.dumps(result, ensure_ascii=False))
            case "bao-cao":
                conn = kho.connect(args.db, create=False)
                try:
                    report = bao_cao.monthly_report(conn, args.thang, args.cua_hang)
                finally:
                    conn.close()
                print(json.dumps(report, ensure_ascii=False) if args.json
                      else bao_cao.format_report(report))
            case "bat-thuong":
                conn = kho.connect(args.db, create=False)
                try:
                    days = bao_cao.unusual_days(conn, args.thang, args.nguong)
                finally:
                    conn.close()
                for d in days:
                    print(f"{d['cua_hang']}\t{d['ngay']}\t{d['doanh_thu_vnd']}\tz={d['z']:+}")
                print(f"{len(days)} ngày bất thường")
            case "phuc-vu":
                api.serve(args.db, args.cong)
    except (InputError, OSError, sqlite3.Error) as exc:
        print(f"lỗi: {exc}", file=sys.stderr)
        return 1
    return 0
