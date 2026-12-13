"""File cố ý có lỗi kiểu để chạy bộ kiểm tĩnh (pyright/mypy/ty). Không chạy như ví dụ."""
import csv
from typing import Literal, TypedDict


class DongCSV(TypedDict):
    txn_id: str
    amount_vnd: int


def tong(cac_dong: list[DongCSV]) -> int:
    return sum(d["amount_vnd"] for d in cac_dong)


def doc(path: str) -> list[DongCSV]:
    with open(path, encoding="utf-8") as f:
        return [{"txn_id": r["txn_id"], "amount_vnd": r["amount_vnd"]}  # lỗi 1: str
                for r in csv.DictReader(f)]


def bao_cao(kenh: Literal["cua_hang", "online"]) -> str:
    return f"Kênh {kenh}"


print(tong(doc("sales.csv")) + " đồng")  # lỗi 2: int + str
bao_cao("zalo")                           # lỗi 3: ngoài Literal
