"""Chạy bằng: python -m sonho_mini [YYYY-MM]"""
import sys
from pathlib import Path

from .doc_tep import tong_thang

DATA = Path(__file__).resolve().parents[2] / "data" / "sales.csv"


def main(argv: list[str]) -> int:
    thang = argv[0] if argv else "2026-12"
    print(f"[{__name__} trong gói {__package__}] Doanh thu {thang}: {tong_thang(DATA, thang)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
