"""Báo cáo tháng và phát hiện ngày bất thường — logic thuần, không biết gì về CLI hay HTTP."""
from __future__ import annotations

import re
import sqlite3
import statistics
from collections import defaultdict
from datetime import date

from so_nho.kho import rows_between
from so_nho.mo_hinh import InputError

MONTH_RE = re.compile(r"(\d{4})-(0[1-9]|1[0-2])")


def month_bounds(month: str) -> tuple[str, str]:
    """'2026-12' -> ('2026-12-01', '2027-01-01'): khoảng nửa mở [đầu tháng, đầu tháng sau)."""
    m = MONTH_RE.fullmatch(month)
    if m is None:
        raise InputError(f"tháng phải có dạng YYYY-MM, nhận {month!r}")
    year, mon = int(m[1]), int(m[2])
    if not 1 <= year <= 9998:
        raise InputError("năm nằm ngoài phạm vi")
    start = date(year, mon, 1)
    end = date(year + 1, 1, 1) if mon == 12 else date(year, mon + 1, 1)
    return start.isoformat(), end.isoformat()


def monthly_report(conn: sqlite3.Connection, month: str,
                   store_id: str | None = None) -> dict[str, object]:
    start, end = month_bounds(month)
    by_category: dict[str, int] = defaultdict(int)
    by_store: dict[str, int] = defaultdict(int)
    count = 0
    for store, _day, category, amount in rows_between(conn, start, end, store_id):
        by_category[category] += amount  # cộng bằng int Python: không tràn, không làm tròn
        by_store[store] += amount
        count += 1
    return {"thang": month, "cua_hang": store_id, "so_giao_dich": count,
            "tong_vnd": sum(by_category.values()),
            "theo_hang_muc": dict(sorted(by_category.items())),
            "theo_cua_hang": dict(sorted(by_store.items()))}


def unusual_days(conn: sqlite3.Connection, month: str,
                 threshold: float = 3.5) -> list[dict[str, object]]:
    """Ngày mà tỉ trọng doanh thu của một cửa hàng lệch xa chính nó (z-score bền, median + MAD)."""
    start, end = month_bounds(month)
    daily: dict[tuple[str, str], int] = defaultdict(int)
    chain: dict[str, int] = defaultdict(int)
    for store, day, _cat, amount in rows_between(conn, start, end):
        daily[store, day] += amount
        chain[day] += amount
    shares: dict[str, dict[str, float]] = defaultdict(dict)
    for (store, day), amount in daily.items():
        shares[store][day] = amount / chain[day]
    found = []
    for store, by_day in sorted(shares.items()):
        values = list(by_day.values())
        if len(values) < 7:
            continue  # quá ít ngày để nói gì về "bình thường"
        med = statistics.median(values)
        mad = statistics.median(abs(v - med) for v in values)
        if mad == 0:
            continue
        for day, v in sorted(by_day.items()):
            z = 0.6745 * (v - med) / mad
            if abs(z) > threshold:
                found.append({"cua_hang": store, "ngay": day,
                              "doanh_thu_vnd": daily[store, day], "z": round(z, 1)})
    return found


def format_report(report: dict[str, object]) -> str:
    def vnd(x: object) -> str:
        return f"{x:,}".replace(",", ".") + " VND"

    lines = [f"Báo cáo tháng {report['thang']}"
             + (f" — cửa hàng {report['cua_hang']}" if report["cua_hang"] else ""),
             f"  Số giao dịch: {report['so_giao_dich']}",
             f"  Tổng        : {vnd(report['tong_vnd'])}"]
    for name, amount in report["theo_hang_muc"].items():  # type: ignore[union-attr]
        lines.append(f"    {name:<20} {vnd(amount):>18}")
    return "\n".join(lines)
