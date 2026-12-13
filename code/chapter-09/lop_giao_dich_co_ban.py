"""Lớp đầu tiên của Lan: từ dict rời rạc tới class GiaoDich.

Minh họa: định nghĩa class, __init__, phương thức, thuộc tính lớp và
thuộc tính đối tượng, __repr__, và nơi Python thật sự cất các thuộc tính.
"""
from datetime import date


class GiaoDich:
    """Một giao dịch bán hàng của chuỗi Hoa Mai."""

    don_vi_tien = "VND"  # thuộc tính lớp: mọi đối tượng dùng chung

    def __init__(self, ma: str, ngay: date, nhom_hang: str, so_tien: int) -> None:
        self.ma = ma  # thuộc tính đối tượng: riêng từng giao dịch
        self.ngay = ngay
        self.nhom_hang = nhom_hang
        self.so_tien = so_tien

    def thang(self) -> str:
        """Trả về khóa tháng dạng 'YYYY-MM' để gộp báo cáo."""
        return f"{self.ngay:%Y-%m}"

    def __repr__(self) -> str:
        return (f"GiaoDich({self.ma!r}, {self.ngay.isoformat()}, "
                f"{self.nhom_hang!r}, {self.so_tien:_} {self.don_vi_tien})")


# Cách cũ: dict. Gõ sai khóa chỉ lộ ra lúc chạy, và lộ ra rất xa chỗ sai.
cu = {"txn_id": "A001", "amount_vnd": 45000}
print("dict gõ sai khóa:", cu.get("amout_vnd"))  # None, không ai báo gì

a1 = GiaoDich("A001", date(2026, 12, 1), "Sách", 45_000)
a2 = GiaoDich("A002", date(2026, 12, 2), "Vở, bút", 25_000)
print(a1)
print("tháng của A002:", a2.thang())

# Phương thức chỉ là hàm nằm trong lớp; a1.thang() tương đương:
print("gọi qua lớp:", GiaoDich.thang(a1))
print("kiểu của GiaoDich.thang:", type(GiaoDich.thang).__name__)
print("kiểu của a1.thang:", type(a1.thang).__name__)

# Thuộc tính đối tượng nằm trong __dict__ của đối tượng...
print("a1.__dict__ có:", list(vars(a1)))
# ...còn thuộc tính lớp nằm trong __dict__ của lớp.
print("'don_vi_tien' trong lớp:", "don_vi_tien" in GiaoDich.__dict__)

# Gán qua đối tượng tạo bản riêng, che thuộc tính lớp, không sửa lớp.
a2.don_vi_tien = "USD"
print("a1:", a1.don_vi_tien, "| a2:", a2.don_vi_tien, "| lớp:", GiaoDich.don_vi_tien)

# Gõ sai tên thuộc tính khi ĐỌC thì báo lỗi ngay, đúng chỗ sai.
try:
    a1.so_tienn
except AttributeError as exc:
    print("AttributeError:", exc)
