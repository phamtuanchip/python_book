"""Race condition: GIL không bảo vệ logic "đọc - tính - ghi" của bạn.

Ta cố ý tách đọc và ghi bằng time.sleep(0) (nhường CPU) để race lộ ra
một cách chắc chắn; trong code thật khoảng hở này nhỏ hơn nhưng vẫn có.
"""
import threading
import time


class SoDu:
    def __init__(self) -> None:
        self.gia_tri = 0
        self.khoa = threading.Lock()

    def cong_khong_khoa(self, tien: int) -> None:
        hien_tai = self.gia_tri          # đọc
        time.sleep(0)                    # thread khác chen vào đây
        self.gia_tri = hien_tai + tien   # ghi đè lên kết quả của thread khác

    def cong_co_khoa(self, tien: int) -> None:
        with self.khoa:                  # chỉ một thread trong đoạn găng
            hien_tai = self.gia_tri
            time.sleep(0)
            self.gia_tri = hien_tai + tien


def chay(ham_ten: str, so_thread: int = 8, lan: int = 200) -> int:
    so_du = SoDu()
    ham = getattr(so_du, ham_ten)

    def cong_viec() -> None:
        for _ in range(lan):
            ham(1000)

    ds = [threading.Thread(target=cong_viec) for _ in range(so_thread)]
    for t in ds:
        t.start()
    for t in ds:
        t.join()
    return so_du.gia_tri


mong_doi = 8 * 200 * 1000
khong_khoa = chay("cong_khong_khoa")
co_khoa = chay("cong_co_khoa")
print("mong đợi           :", f"{mong_doi:,}")
print("không khóa đúng?   :", khong_khoa == mong_doi, "| bị mất tiền?", khong_khoa < mong_doi)
print("có Lock đúng?      :", co_khoa == mong_doi, f"({co_khoa:,})")
