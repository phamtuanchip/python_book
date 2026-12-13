"""itertools và comprehension, kể cả unpack trong comprehension
(từ Python 3.15, PEP 798).
"""
import itertools as it
from operator import itemgetter

gd = [  # (cửa hàng, ngày, số tiền) - hư cấu
    (3, "2026-12-01", 45_000), (3, "2026-12-02", 25_000),
    (17, "2026-12-01", 30_000), (21, "2026-12-03", 12_000), (17, "2026-12-03", 8_000),
]

# groupby chỉ gom các phần tử LIỀN NHAU -> phải sắp xếp trước
print("groupby không sort:", [k for k, _ in it.groupby(gd, key=itemgetter(0))])
theo_ch = {k: sum(t for *_, t in g) for k, g in it.groupby(sorted(gd), key=itemgetter(0))}
print("tổng theo cửa hàng:", theo_ch)

print("batched(3):", [len(lo) for lo in it.batched(gd, 3)])  # từ 3.12
print("islice 2 đầu:", list(it.islice(gd, 2)))
print("lũy kế:", list(it.accumulate(t for *_, t in gd)))
print("pairwise ngày:", list(it.pairwise(sorted({d for _, d, _ in gd}))))  # từ 3.10
print("chain:", list(it.chain([1, 2], (3,), "ab")))

# Comprehension: list, set, dict, generator
print("set cửa hàng:", sorted({ch for ch, *_ in gd}))
print("dict lớn nhất:", {ch: t for ch, _, t in sorted(gd, key=itemgetter(2))})

# PEP 798: unpack ngay trong comprehension (Python 3.15)
lo_theo_ngay = [["A001", "A002"], ["A003"], [], ["A004"]]
print("[*x for x in ...]:", [*lo for lo in lo_theo_ngay])
print("tương đương cũ   :", [ma for lo in lo_theo_ngay for ma in lo])
cau_hinh = [{"thue": 8, "tien_te": "VND"}, {"thue": 10}, {"cua_hang": 17}]
print("{**d for d in ...}:", {**d for d in cau_hinh})  # khóa sau đè khóa trước
print("{*x ...} :", sorted({*lo for lo in lo_theo_ngay}))
print("(*x ...) :", list(*lo for lo in lo_theo_ngay))  # generator, vẫn lười

# Biến vòng lặp của comprehension không rò ra ngoài (từ Python 3)
ma = "giữ nguyên"
_ = [ma for ma in ["X"]]
print("ma sau comprehension:", ma)
