"""Phát hiện ngày bất thường: z-score cổ điển so với z-score "bền" (median + MAD).

Mỗi cửa hàng được so với chính nó. Dữ liệu có cài hai lỗi (HM17 nhập thừa số 0,
HM05 máy hỏng). Mùa tựu trường và cuối năm là biến động THẬT, không phải lỗi.
"""
from datetime import date

import numpy as np

from _du_lieu_hoa_mai import ANOMALIES, DAYS, STORES, daily_sales

sales = np.array([a for _, _, a in daily_sales()], dtype=np.float64).reshape(len(STORES), len(DAYS))
# daily_sales() sinh theo thứ tự cửa hàng rồi tới ngày, nên reshape là đúng thứ tự.


def zscore(x: np.ndarray) -> np.ndarray:
    return (x - x.mean(axis=1, keepdims=True)) / x.std(axis=1, ddof=1, keepdims=True)


def robust_z(x: np.ndarray) -> np.ndarray:
    med = np.median(x, axis=1, keepdims=True)
    mad = np.median(np.abs(x - med), axis=1, keepdims=True)
    return 0.6745 * (x - med) / mad  # 0,6745: để MAD tương đương độ lệch chuẩn khi phân phối chuẩn


def report(name: str, z: np.ndarray, threshold: float, show_all: bool = False) -> None:
    hits = np.argwhere(np.abs(z) > threshold)
    found = {(STORES[i], DAYS[j]) for i, j in hits}
    caught = sorted(f"{s} {d:%d/%m}" for s, d in found & ANOMALIES.keys())
    print(f"{name:<18} ngưỡng {threshold}: {len(found):>3} ngày bị gắn cờ, "
          f"bắt được lỗi cài sẵn: {caught}")
    if show_all:
        for i, j in sorted(hits.tolist(), key=lambda ij: -abs(z[ij[0], ij[1]])):
            print(f"    {STORES[i]} {DAYS[j]:%d/%m}  z = {z[i, j]:+.1f}")


report("z-score cổ điển", zscore(sales), 3.0)
report("z-score bền (MAD)", robust_z(sales), 3.5)

# Điểm yếu của z-score cổ điển: chính ngày lỗi kéo trung bình và độ lệch chuẩn lên.
i = STORES.index("HM17")
row = sales[i]
clean = np.delete(row, DAYS.index(next(d for s, d in ANOMALIES if s == "HM17")))
print(f"HM17: độ lệch chuẩn có ngày lỗi {row.std(ddof=1) / 1e6:.1f} tr, "
      f"bỏ ngày lỗi {clean.std(ddof=1) / 1e6:.1f} tr".replace(".", ","))

# Bớt báo động giả: so mỗi ngày với các cửa hàng KHÁC cùng ngày (mùa vụ ảnh hưởng cả chuỗi).
share = sales / sales.sum(axis=0, keepdims=True)  # tỉ trọng của cửa hàng trong ngày
report("tỉ trọng + MAD", robust_z(share), 3.5, show_all=True)

# Một số 0 thừa đổi cả kết luận: tăng trưởng 11→12 của HM17 trước và sau khi sửa ngày 14/11.
months = np.array([d.month for d in DAYS])
fixed = row.copy()
fixed[DAYS.index(date(2026, 11, 14))] /= 10
for label, r in [("chưa sửa", row), ("đã sửa", fixed)]:
    change = r[months == 12].sum() / r[months == 11].sum() - 1
    print(f"HM17 tháng 12 so với tháng 11, {label}: {change:+.1%}".replace(".", ","))
