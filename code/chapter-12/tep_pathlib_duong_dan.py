"""pathlib: đường dẫn là đối tượng, không phải chuỗi.

Minh họa: ghép đường dẫn bằng /, các thành phần (name, stem, suffix),
tìm file bằng glob, tạo thư mục, đọc/ghi nhanh, và ghi "nguyên tử"
bằng file tạm + replace. Mọi thao tác ghi diễn ra trong thư mục tạm.
"""
import os
import tempfile
from pathlib import Path, PurePosixPath, PureWindowsPath

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
print("tên:", DATA.name, "| stem:", DATA.stem, "| suffix:", DATA.suffix)
print("thư mục cha:", DATA.parent.name, "| tồn tại:", DATA.exists(), "| là file:", DATA.is_file())
print("đường dẫn tương đối từ code/:", DATA.relative_to(DATA.parents[1]).as_posix())

# Cùng một đường dẫn logic, hai hệ điều hành
p = PurePosixPath("du_lieu") / "2026" / "cua_hang_17.csv"
w = PureWindowsPath("du_lieu") / "2026" / "cua_hang_17.csv"
print("POSIX:", p, "| Windows:", w, "| đổi đuôi:", p.with_suffix(".csv.zst"))

with tempfile.TemporaryDirectory() as tmp:
    goc = Path(tmp)
    for thang in ("2026-11", "2026-12"):
        thu_muc = goc / "hoa_mai" / thang
        thu_muc.mkdir(parents=True, exist_ok=True)  # như mkdir -p
        for ch in (3, 17):
            (thu_muc / f"cua_hang_{ch:02d}.csv").write_text("txn_id,amount_vnd\n", encoding="utf-8")
    (goc / "hoa_mai" / "ghi_chu.txt").write_text("không phải CSV", encoding="utf-8")

    tat_ca = sorted(f.relative_to(goc).as_posix() for f in goc.rglob("*.csv"))
    print("rglob *.csv:", len(tat_ca), "file, ví dụ:", tat_ca[0])
    print("glob tháng 12:", sorted(f.name for f in (goc / "hoa_mai").glob("2026-12/*.csv")))
    print("khớp mẫu:", PurePosixPath("hoa_mai/2026-12/cua_hang_17.csv").full_match("hoa_mai/**/*_17.csv"))

    # Ghi nguyên tử: ghi ra file tạm cùng thư mục rồi replace().
    # Người đọc chỉ thấy file cũ hoặc file mới hoàn chỉnh, không bao giờ thấy file dở.
    bao_cao = goc / "bao_cao.csv"
    bao_cao.write_text("thang,tong\n2026-12,0\n", encoding="utf-8")
    tam = bao_cao.with_name(bao_cao.name + ".tmp")
    tam.write_text("thang,tong\n2026-12,70000\n", encoding="utf-8", newline="\n")  # giữ \n trên mọi HĐH
    tam.replace(bao_cao)  # os.replace: nguyên tử trên cùng một ổ đĩa
    print("báo cáo:", bao_cao.read_text(encoding="utf-8").splitlines()[-1], "| file tạm còn?", tam.exists())
    print("kích thước:", bao_cao.stat().st_size, "byte (25 ký tự, xuống dòng \\n)")

print("thư mục tạm đã xóa:", not goc.exists())
print("os.fspath trả về str:", type(os.fspath(DATA)).__name__)
