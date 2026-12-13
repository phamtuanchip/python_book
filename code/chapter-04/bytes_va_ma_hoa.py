"""str là văn bản, bytes là dữ liệu thô. encode/decode là cây cầu giữa hai thế giới.

Mô phỏng ba sự cố thật khi đọc file của cửa hàng: BOM do Excel ghi,
file cũ mã hóa Windows-1258, và lỗi "mojibake" khi giải mã sai bảng mã.
"""
import locale
import sys

text = "Vở, bút"
data = text.encode("utf-8")
print("str  :", text, "->", len(text), "ký tự")
print("bytes:", data, "->", len(data), "byte")
print("Từng byte (hex):", data.hex(" "))

print("\nGiải mã sai bằng latin-1 (mojibake):", data.decode("latin-1"))
print("Giải mã đúng utf-8                 :", data.decode("utf-8"))

broken = data[:3]                         # cắt giữa ký tự "ở" (3 byte)
try:
    broken.decode("utf-8")
except UnicodeDecodeError as err:
    print("Cắt giữa ký tự:", err.reason, "tại byte", err.start)
print("errors='replace':", broken.decode("utf-8", errors="replace"))

excel = "\ufefftxn_id,amount".encode("utf-8")   # Excel "CSV UTF-8" thêm BOM ở đầu
print("\nHeader đọc bằng utf-8    :", repr(excel.decode("utf-8").split(",")[0]))
print("Header đọc bằng utf-8-sig:", repr(excel.decode("utf-8-sig").split(",")[0]))

legacy = "Sách".encode("cp1258")             # bảng mã Windows tiếng Việt cũ
print("\ncp1258 :", legacy.hex(" "), "->", legacy.decode("cp1258"))
print("utf-8  :", "Sách".encode("utf-8").hex(" "))

# UTF-8 mode mặc định từ Python 3.15 (PEP 686): open() không còn phụ thuộc locale.
print("\nsys.flags.utf8_mode           :", sys.flags.utf8_mode)
print("Bảng mã locale của hệ điều hành:", locale.getencoding())
print("Bảng mã mặc định của open()    :", locale.getpreferredencoding(False))
