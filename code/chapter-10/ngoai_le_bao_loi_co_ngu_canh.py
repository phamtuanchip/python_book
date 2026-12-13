"""Ném đúng ngoại lệ, với đủ ngữ cảnh: lớp lỗi riêng, raise ... from,
add_note (từ Python 3.11, PEP 678), và luồng try/except/else/finally.
"""
import csv
import io
import traceback
from datetime import date

from _du_lieu_cua_hang_17 import tao_csv_cua_hang_17


class SoNhoError(Exception):
    """Gốc của mọi lỗi nghiệp vụ trong Sổ nhỏ."""


class DongKhongHopLe(SoNhoError):
    def __init__(self, tep: str, dong: int, ly_do: str) -> None:
        so_dong = f"{dong:_}".replace("_", ".")  # 4812 -> "4.812" kiểu Việt Nam
        super().__init__(f"{tep}, dòng {so_dong}: {ly_do}")
        self.tep, self.dong, self.ly_do = tep, dong, ly_do


def doc_giao_dich(nguon: io.StringIO, tep: str) -> list[tuple[date, int]]:
    ket_qua = []
    reader = csv.DictReader(nguon)
    for row in reader:
        try:
            ngay = date.fromisoformat(row["sold_on"])
        except ValueError as exc:  # chỉ bọc đúng thao tác có thể sai
            raise DongKhongHopLe(tep, reader.line_num, f"ngày {row['sold_on']!r} không tồn tại") from exc
        ket_qua.append((ngay, int(row["amount_vnd"])))
    return ket_qua


def nhap(tep: str, noi_dung: str) -> int | None:
    print(f"-- nhập {tep}")
    try:
        ds = doc_giao_dich(io.StringIO(noi_dung), tep)
    except DongKhongHopLe as exc:
        exc.add_note("Gợi ý: kiểm tra cột sold_on trong file gốc của cửa hàng.")
        print("Lỗi:", exc)
        print("  nguyên nhân gốc:", repr(exc.__cause__))
        print("  ghi chú:", exc.__notes__)
        return None
    else:  # chỉ chạy khi KHÔNG có ngoại lệ
        print(f"  đọc được {len(ds):_} giao dịch".replace("_", "."))
        return sum(t for _, t in ds)
    finally:  # luôn chạy, kể cả khi đã return
        print(f"-- xong {tep}")


print("Tổng:", nhap("cua_hang_17.csv", tao_csv_cua_hang_17()))
print("Tổng:", nhap("cua_hang_17_da_sua.csv", tao_csv_cua_hang_17(dong_loi=0)))

# Toàn bộ traceback khi lỗi được để thoát ra ngoài: cả hai tầng, cả ghi chú.
try:
    try:
        doc_giao_dich(io.StringIO(tao_csv_cua_hang_17()), "cua_hang_17.csv")
    except DongKhongHopLe as exc:
        exc.add_note("Lượt nhập: 2026-06-03, người chạy: Lan")
        raise
except SoNhoError as exc:
    print("".join(traceback.format_exception(exc)), end="")
