"""Frame: mỗi lời gọi hàm có một khung (frame) giữ biến cục bộ và vị trí đang chạy.

Ta đi ngược chuỗi frame bằng sys._getframe() và f_back, giống traceback.
"""
import sys


def doc_dong(so_dong: int) -> None:
    ham_dang_chay = sys._getframe()
    print("Ngăn xếp frame, trong cùng trước:")
    f = ham_dang_chay
    while f is not None:
        co = f.f_code
        bien = {k: v for k, v in f.f_locals.items() if not k.startswith("_") and k.islower()
                and isinstance(v, (int, str))}
        print(f"  {co.co_name:<14} dòng {f.f_lineno:<3} biến: {bien}")
        f = f.f_back


def nhap_file(ten_file: str) -> None:
    dem = 4812
    doc_dong(dem)


def chay_bao_cao() -> None:
    cua_hang = 17
    nhap_file("ch17.csv")


chay_bao_cao()

# Frame giữ tham chiếu tới biến cục bộ: giữ frame lâu là giữ cả dữ liệu lâu.
def tao_frame():
    du_lieu_lon = list(range(1000))
    return sys._getframe()

fr = tao_frame()
print("frame đã xong vẫn giữ biến:", len(fr.f_locals["du_lieu_lon"]), "phần tử")
print("kiểu của f_locals (PEP 667, từ Python 3.13):", type(fr.f_locals).__name__)
