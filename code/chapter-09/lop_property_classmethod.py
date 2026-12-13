"""property, classmethod, staticmethod: giữ bất biến của đối tượng.

Minh họa: kiểm tra số tiền ngay khi gán (không chỉ lúc tạo), hàm tạo
thay thế from_row bằng classmethod, và cached_property cho giá trị
tính một lần.
"""
from datetime import date
from functools import cached_property


class GiaoDich:
    def __init__(self, ma: str, ngay: date, so_tien: int) -> None:
        self.ma = ma
        self.ngay = ngay
        self.so_tien = so_tien  # đi qua setter bên dưới, được kiểm tra luôn

    @property
    def so_tien(self) -> int:
        return self._so_tien

    @so_tien.setter
    def so_tien(self, gia_tri: int) -> None:
        if not isinstance(gia_tri, int) or isinstance(gia_tri, bool):
            raise TypeError(f"{self.ma}: số tiền phải là int (đồng), nhận {type(gia_tri).__name__}")
        if gia_tri < 0:
            raise ValueError(f"{self.ma}: số tiền âm {gia_tri}")
        self._so_tien = gia_tri

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "GiaoDich":
        """Hàm tạo thay thế: nhận một dòng CSV đã đọc."""
        return cls(row["txn_id"], date.fromisoformat(row["sold_on"]),
                   cls.doc_so_tien(row["amount_vnd"]))

    @staticmethod
    def doc_so_tien(chuoi: str) -> int:
        """Không cần self hay cls: chỉ là hàm tiện ích đặt đúng chỗ."""
        return int(chuoi.replace(".", "").replace("_", ""))

    @cached_property
    def khoa_bao_cao(self) -> str:
        print(f"  (tính khoa_bao_cao cho {self.ma})")
        return f"{self.ngay:%Y-%m}/{self.ma}"


g = GiaoDich.from_row({"txn_id": "A001", "sold_on": "2026-12-01", "amount_vnd": "45.000"})
print(g.ma, g.so_tien)

for xau in (-5, 45000.0, True):
    try:
        g.so_tien = xau
    except (TypeError, ValueError) as exc:
        print(type(exc).__name__ + ":", exc)

print(g.khoa_bao_cao)
print(g.khoa_bao_cao)  # lần hai lấy từ __dict__, không tính lại
print("đã cache trong __dict__:", "khoa_bao_cao" in vars(g))


class GiaoDichHoaMai(GiaoDich):
    pass


# classmethod nhận cls là lớp thực tế được gọi, nên lớp con tạo đúng kiểu
h = GiaoDichHoaMai.from_row({"txn_id": "A002", "sold_on": "2026-12-02", "amount_vnd": "25000"})
print(type(h).__name__, h.so_tien)

# property là một descriptor nằm trong lớp
print("GiaoDich.so_tien là:", type(GiaoDich.__dict__["so_tien"]).__name__)
