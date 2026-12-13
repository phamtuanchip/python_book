"""Xử lý file lớn theo luồng, nén bằng compression.zstd (từ Python 3.14,
PEP 784).

Sinh 300.000 dòng giao dịch hư cấu (seed cố định), ghi thẳng vào file
.csv.zst từng dòng, rồi đọc lại từng dòng để cộng tổng. So kích thước
với gzip, và đo đỉnh bộ nhớ: đọc theo luồng vs đọc hết vào RAM.
"""
import csv
import random
import tempfile
import timeit
import tracemalloc
from compression import gzip, zstd
from pathlib import Path

N = 300_000


def sinh_dong(n: int):
    rng = random.Random(2026)
    nhom = ["Sách", "Vở, bút", "Dụng cụ học tập", "Quà tặng"]
    for i in range(n):
        yield (f"H{i:07d}", f"2026-09-{rng.randint(1, 30):02d}", rng.choice(nhom),
               rng.randrange(5_000, 300_000, 500))


def tong_theo_luong(p: Path) -> tuple[int, int]:
    dem = tong = 0
    with zstd.open(p, "rt", encoding="utf-8", newline="") as f:  # giải nén dần
        for row in csv.DictReader(f):
            dem += 1
            tong += int(row["amount_vnd"])
    return dem, tong


def tong_doc_het(p: Path) -> tuple[int, int]:
    noi_dung = zstd.decompress(p.read_bytes()).decode("utf-8")  # cả file trong RAM
    rows = list(csv.DictReader(noi_dung.splitlines()))
    return len(rows), sum(int(r["amount_vnd"]) for r in rows)


def dinh(ham, *args):
    tracemalloc.start()
    kq = ham(*args)
    _, d = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return kq, d


with tempfile.TemporaryDirectory() as tmp:
    p_zst, p_gz, p_csv = (Path(tmp) / f"thang_9.{d}" for d in ("csv.zst", "csv.gz", "csv"))
    with (zstd.open(p_zst, "wt", encoding="utf-8", newline="") as fz,
          gzip.open(p_gz, "wt", encoding="utf-8", newline="") as fg,
          open(p_csv, "w", encoding="utf-8", newline="") as fc):
        ws = [csv.writer(f, lineterminator="\n") for f in (fz, fg, fc)]
        for w in ws:
            w.writerow(["txn_id", "sold_on", "category", "amount_vnd"])
        for dong in sinh_dong(N):  # không bao giờ giữ cả 300.000 dòng
            for w in ws:
                w.writerow(dong)

    goc = p_csv.stat().st_size
    print(f"CSV gốc : {goc / 2**20:5.1f} MiB")
    for ten, p in (("zstd", p_zst), ("gzip", p_gz)):
        print(f"{ten:<8}: {p.stat().st_size / 2**20:5.1f} MiB (nhỏ hơn {goc / p.stat().st_size:.0f} lần)")
    print("khung zstd ghi kích thước gốc?", zstd.get_frame_info(p_zst.read_bytes()[:18]).decompressed_size)

    (dem, tong), d_luong = dinh(tong_theo_luong, p_zst)
    (dem2, tong2), d_het = dinh(tong_doc_het, p_zst)
    print(f"{dem:_} dòng, tổng {tong:_} VND; hai cách cùng kết quả: {(dem, tong) == (dem2, tong2)}")
    print(f"đỉnh bộ nhớ theo luồng: dưới 1 MiB? {d_luong < 2**20}")
    print(f"đỉnh bộ nhớ đọc hết   : ~{round(d_het / 2**20, -1):.0f} MiB (gấp hơn 100 lần? {d_het > 100 * d_luong})")

    # Tốc độ nén ở mức mặc định của mỗi bên (zstd: 3, gzip: 9), trên máy tác giả
    du_lieu = p_csv.read_bytes()
    t_z = min(timeit.repeat(lambda: zstd.compress(du_lieu), number=3, repeat=3))
    t_g = min(timeit.repeat(lambda: gzip.compress(du_lieu), number=3, repeat=3))
    print("zstd nén nhanh hơn gzip ít nhất 2 lần?", t_g > 2 * t_z)
