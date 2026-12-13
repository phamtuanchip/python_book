"""Sự cố cửa hàng số 17: một ngày 31/02 làm sập cả lượt nhập.

Phiên bản ngây thơ: không xử lý lỗi gì. Chương trình chết ở dòng 4.812,
traceback chỉ nói "day is out of range for month" mà không nói dòng nào,
file nào. Đọc traceback từ DƯỚI LÊN.
# verify: allow-fail
"""
import csv
import io
from datetime import date

from _du_lieu_cua_hang_17 import tao_csv_cua_hang_17


def doc_giao_dich(nguon: io.StringIO) -> list[tuple[date, int]]:
    ket_qua = []
    for row in csv.DictReader(nguon):
        ket_qua.append((date.fromisoformat(row["sold_on"]), int(row["amount_vnd"])))
    return ket_qua


def tong_thang(nguon: io.StringIO) -> int:
    return sum(tien for _, tien in doc_giao_dich(nguon))


print("Bắt đầu nhập cửa hàng 17...")
print("Tổng tháng 2:", tong_thang(io.StringIO(tao_csv_cua_hang_17())))
print("Dòng này không bao giờ được in.")
