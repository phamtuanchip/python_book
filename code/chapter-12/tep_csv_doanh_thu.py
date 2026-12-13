"""Đọc và ghi CSV đúng cách với code/data/sales.csv của sách.

Minh họa: vì sao không split(","), DictReader + kiểm tra tiêu đề,
gộp theo tháng, ghi báo cáo bằng csv.writer (tự đặt ngoặc kép),
và đọc CSV dùng dấu chấm phẩy.
"""
import csv
import io
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
COT_BAT_BUOC = {"txn_id", "sold_on", "category", "amount_vnd"}


def tong_theo_thang(f: io.TextIOBase) -> dict[str, int]:
    reader = csv.DictReader(f, strict=True)
    thieu = COT_BAT_BUOC - set(reader.fieldnames or [])
    if thieu:
        raise ValueError(f"thiếu cột: {sorted(thieu)}")
    tong: defaultdict[str, int] = defaultdict(int)
    for row in reader:
        tong[row["sold_on"][:7]] += int(row["amount_vnd"])
    return dict(tong)


if __name__ == "__main__":
    dong_3 = DATA.read_text(encoding="utf-8").splitlines()[2]
    print("dòng thô    :", dong_3)
    print("split(',')  :", dong_3.split(","))
    print("csv.reader  :", next(csv.reader([dong_3])))

    with DATA.open(encoding="utf-8", newline="") as f:
        theo_thang = tong_theo_thang(f)
    print("tổng theo tháng:", theo_thang)
    print("tháng 12/2026:", f"{theo_thang['2026-12']:_}".replace("_", "."), "VND")

    ra = io.StringIO(newline="")
    w = csv.writer(ra, lineterminator="\n")
    w.writerow(["thang", "nhom", "ghi_chu", "tong_vnd"])
    w.writerow(["2026-12", "Vở, bút", 'khách nói "rẻ"', 25000])
    print(ra.getvalue(), end="")

    # Một số bản Excel theo vùng xuất CSV bằng dấu chấm phẩy
    excel_vn = 'txn_id;sold_on;category;amount_vnd\nA009;2026-12-05;"Sách; truyện";15000\n'
    print("delimiter=';':", next(csv.DictReader(io.StringIO(excel_vn), delimiter=";")))

    try:
        tong_theo_thang(io.StringIO("ma,ngay\nA1,2026-12-01\n"))
    except ValueError as exc:
        print("ValueError:", exc)
