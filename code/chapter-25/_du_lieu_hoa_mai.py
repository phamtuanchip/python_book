"""Sinh dữ liệu doanh thu ngày (hư cấu) của 38 cửa hàng Hoa Mai, 01/09–31/12/2026.

Tất định (seed cố định). Có cài sẵn hai điểm bất thường để các ví dụ đi tìm:
- HM17, 14/11/2026: nhập thừa một số 0 (doanh thu gấp 10);
- HM05, 03/10/2026: máy bán hàng hỏng, doanh thu 0.
"""
from __future__ import annotations

import random
from datetime import date, timedelta

STORES = [f"HM{i:02d}" for i in range(1, 39)]
START = date(2026, 9, 1)
DAYS = [START + timedelta(d) for d in range((date(2027, 1, 1) - START).days)]
ANOMALIES = {("HM17", date(2026, 11, 14)): "x10", ("HM05", date(2026, 10, 3)): "zero"}


def daily_sales(seed: int = 38) -> list[tuple[str, date, int]]:
    """Trả về danh sách (mã cửa hàng, ngày, doanh thu VND), làm tròn tới 1.000 đồng."""
    rng = random.Random(seed)
    base = {s: rng.randrange(4_000_000, 15_000_000, 100_000) for s in STORES}
    rows = []
    for store in STORES:
        for day in DAYS:
            factor = 1.0
            if day.month == 9 and day.day <= 15:
                factor *= 1.8  # mùa tựu trường
            if day.weekday() >= 5:
                factor *= 1.3  # cuối tuần
            if day.month == 12 and day.day >= 20:
                factor *= 1.4  # mua thiệp, lịch cuối năm
            amount = base[store] * factor * rng.gauss(1.0, 0.12)
            amount = max(0, round(amount, -3))
            match ANOMALIES.get((store, day)):
                case "x10":
                    amount *= 10
                case "zero":
                    amount = 0
            rows.append((store, day, int(amount)))
    return rows
