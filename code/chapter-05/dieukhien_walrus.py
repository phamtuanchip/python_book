"""Toán tử walrus := (PEP 572, Python 3.8): gán ngay trong biểu thức.

Đọc một luồng dữ liệu theo từng khối, và lọc-rồi-dùng trong comprehension
mà không phải tính một hàm hai lần.
"""
import io
import re

du_lieu = io.StringIO("A001,45000\nA002,25000\nA003,30000\n")

print("1) Vòng lặp đọc khối: không cần 'while True' + 'break'")
while (khoi := du_lieu.read(11)):
    print(f"   đọc {len(khoi):>2} ký tự: {khoi!r}")

print("\n2) Dùng lại kết quả của regex ngay trong điều kiện")
MAU = re.compile(r"(?P<ma>[A-Z]\d{3}),(?P<tien>\d+)")
for dong in ["A001,45000", "tiêu đề", "A003,30000"]:
    if (m := MAU.fullmatch(dong)) is not None:
        print(f"   {m['ma']} -> {int(m['tien']):,} đ")
    else:
        print(f"   bỏ qua dòng không hợp lệ: {dong!r}")

print("\n3) Comprehension: tính một lần, vừa lọc vừa giữ")
so_goi = 0


def chuan_hoa(ten: str) -> str:
    global so_goi
    so_goi += 1
    return ten.strip().lower()


ten_hang = ["  Vở 96 trang", "", "Bút bi ", "   ", "SGK Toán 5"]
sach = [t for ten in ten_hang if (t := chuan_hoa(ten))]
print("   kết quả:", sach)
print("   số lần gọi chuan_hoa:", so_goi, "(một lần cho mỗi phần tử)")

print("\n4) Biến walrus trong comprehension rò ra phạm vi bao ngoài")
tong = 0
luy_ke = [tong := tong + x for x in [45000, 25000, 30000]]
print("   lũy kế:", luy_ke, "| tong sau comprehension =", tong)
