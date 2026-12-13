"""Nhóm theo (cửa hàng, tháng) bằng Python thuần: defaultdict, Counter, và bẫy của groupby.

Kết quả: bảng doanh thu tháng của toàn chuỗi, top 5 cửa hàng tháng 12, tăng trưởng 11→12.
"""
from collections import Counter, defaultdict
from itertools import groupby

from _du_lieu_hoa_mai import daily_sales

rows = daily_sales()


def trieu(x: int) -> str:
    """16290.2 triệu -> '16.290,2 tr' (dấu chấm ngăn nghìn, dấu phẩy thập phân)."""
    return f"{x / 1e6:,.1f}".translate(str.maketrans(",.", ".,")) + " tr"


by_store_month: dict[tuple[str, int], int] = defaultdict(int)
for store, day, amount in rows:
    by_store_month[store, day.month] += amount

by_month = Counter()
for (store, month), amount in by_store_month.items():
    by_month[month] += amount
print("Doanh thu toàn chuỗi theo tháng:")
for month in sorted(by_month):
    print(f"  {month:>2}/2026  {trieu(by_month[month]):>12}")

dec = Counter({store: amt for (store, month), amt in by_store_month.items() if month == 12})
print("Top 5 cửa hàng tháng 12:", [(s, trieu(a)) for s, a in dec.most_common(5)])

growth = {store: by_store_month[store, 12] / by_store_month[store, 11] - 1
          for store in {s for s, _ in by_store_month}}
best = max(growth, key=growth.get)
worst = min(growth, key=growth.get)
pct = lambda x: f"{x:+.1%}".replace(".", ",")  # noqa: E731
print(f"Tăng mạnh nhất 11→12: {best} {pct(growth[best])}; yếu nhất: {worst} {pct(growth[worst])}")

# Bẫy: itertools.groupby chỉ gom các phần tử LIỀN NHAU có cùng khóa.
shuffled = sorted(rows, key=lambda r: r[1])  # sắp theo ngày -> các cửa hàng xen kẽ
groups_unsorted = sum(1 for _ in groupby(shuffled, key=lambda r: r[0]))
groups_sorted = sum(1 for _ in groupby(sorted(shuffled), key=lambda r: r[0]))
print(f"groupby trên dữ liệu chưa sắp theo cửa hàng: {groups_unsorted} nhóm (sai); "
      f"đã sắp: {groups_sorted} nhóm")
