"""numpy: cùng phép nhóm nhưng trên ma trận 38 cửa hàng × 122 ngày, không vòng lặp Python.

Đối chiếu với cách làm Python thuần để chắc hai bên cho cùng một con số.
"""
from collections import defaultdict

import numpy as np

from _du_lieu_hoa_mai import DAYS, STORES, daily_sales

rows = daily_sales()
store_idx = {s: i for i, s in enumerate(STORES)}
day_idx = {d: j for j, d in enumerate(DAYS)}

sales = np.zeros((len(STORES), len(DAYS)), dtype=np.int64)  # int64: không tràn với tiền VND
for store, day, amount in rows:
    sales[store_idx[store], day_idx[day]] = amount
print("Ma trận:", sales.shape, sales.dtype, f"{sales.nbytes:,} byte".replace(",", "."))

months = np.array([d.month for d in DAYS])
monthly = np.stack([sales[:, months == m].sum(axis=1) for m in (9, 10, 11, 12)], axis=1)
print("Tổng theo tháng (triệu):", (monthly.sum(axis=0) / 1e6).round(1).tolist())

pure: dict[int, int] = defaultdict(int)
for _, day, amount in rows:
    pure[day.month] += amount
print("Khớp với Python thuần:", monthly.sum(axis=0).tolist() == [pure[m] for m in (9, 10, 11, 12)])

top5 = np.argsort(monthly[:, 3])[::-1][:5]  # cột 3 = tháng 12
print("Top 5 tháng 12:", [STORES[i] for i in top5])

growth = monthly[:, 3] / monthly[:, 2] - 1
print("Số cửa hàng tăng trưởng 11→12 trên 15%:", int((growth > 0.15).sum()))

weekday = np.array([d.weekday() for d in DAYS])
ratio = sales[:, weekday >= 5].mean() / sales[:, weekday < 5].mean()
print(f"Cuối tuần / ngày thường: {ratio:.2f}".replace(".", ","))

# Broadcasting: chia mỗi hàng cho trung bình của chính hàng đó -> chỉ số tương đối.
relative = sales / sales.mean(axis=1, keepdims=True)
print("Kích thước sau broadcasting:", relative.shape, "| giá trị lớn nhất:",
      f"{relative.max():.1f}", "tại", STORES[np.unravel_index(relative.argmax(), relative.shape)[0]])
