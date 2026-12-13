"""Encoding khi đọc ghi tệp: UTF-8, BOM của Excel, UTF-16, mojibake,
errors=..., và việc dịch xuống dòng của chế độ văn bản.
"""
import io
import tempfile
from pathlib import Path

TEN = "Vở, bút"
print("ký tự:", len(TEN), "| byte UTF-8:", len(TEN.encode("utf-8")), TEN.encode("utf-8"))

with tempfile.TemporaryDirectory() as tmp:
    goc = Path(tmp)
    # Ba cách một file "giống nhau" có thể được lưu
    (goc / "utf8.csv").write_bytes(f"category\n{TEN}\n".encode("utf-8"))
    (goc / "excel_bom.csv").write_bytes(f"category\n{TEN}\n".encode("utf-8-sig"))
    (goc / "unicode_text.txt").write_bytes(f"category\n{TEN}\n".encode("utf-16"))

    for ten in ("utf8.csv", "excel_bom.csv", "unicode_text.txt"):
        tho = (goc / ten).read_bytes()
        print(f"{ten:<17} 4 byte đầu: {tho[:4]!r}")

    # Đọc file có BOM bằng utf-8: tên cột bị dính ký tự vô hình U+FEFF
    tieu_de = (goc / "excel_bom.csv").read_text(encoding="utf-8").splitlines()[0]
    print("utf-8     ->", repr(tieu_de), "| == 'category'?", tieu_de == "category")
    tieu_de = (goc / "excel_bom.csv").read_text(encoding="utf-8-sig").splitlines()[0]
    print("utf-8-sig ->", repr(tieu_de), "| == 'category'?", tieu_de == "category")
    print("utf-8-sig đọc cả file không BOM:", (goc / "utf8.csv").read_text(encoding="utf-8-sig").splitlines())
    print("utf-16 (BOM tự nhận chiều byte):", (goc / "unicode_text.txt").read_text(encoding="utf-16").split("\n")[1])

    # Sai encoding: lỗi rõ ràng (tốt) hoặc chữ rác im lặng (tệ)
    try:
        (goc / "utf8.csv").read_text(encoding="ascii")
    except UnicodeDecodeError as exc:
        print("UnicodeDecodeError:", exc.reason, "tại byte", exc.start)
    print("đọc UTF-8 bằng cp1252 (mojibake):", (goc / "utf8.csv").read_text(encoding="cp1252").split("\n")[1])
    print("errors='replace':", (goc / "utf8.csv").read_text(encoding="ascii", errors="replace").split("\n")[1])

    # open() không ghi encoding: Python 3.15 mặc định UTF-8 (PEP 686)
    with open(goc / "utf8.csv") as f:
        print("encoding mặc định:", f.encoding)

# Chế độ văn bản dịch xuống dòng; newline="" tắt việc dịch (bắt buộc với csv)
THO = b"A001\r\nA002\r\n"  # file tạo trên Windows
print("newline=None:", io.TextIOWrapper(io.BytesIO(THO), encoding="utf-8").read().encode())
print("newline=''  :", io.TextIOWrapper(io.BytesIO(THO), encoding="utf-8", newline="").read().encode())
