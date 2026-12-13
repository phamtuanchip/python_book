"""Góc chuyên sâu: Sổ nhỏ chịu được mùa tựu trường không? Đo đường nhập và đường báo cáo.

- Nhập 60.000 giao dịch (seed cố định) lần đầu, rồi nhập lại y nguyên (toàn bản trùng).
- EXPLAIN QUERY PLAN của truy vấn báo cáo tháng: có dùng chỉ mục idx_sales_day không?
- Chi phí bộ nhớ của một Sale (dataclass slots=True) so với dict cùng nội dung.
Thời gian in dưới dạng tỉ lệ/ngưỡng vì phụ thuộc máy.
"""
import random
import sys
import tempfile
import time
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "so_nho" / "src"))

from so_nho.bao_cao import monthly_report  # noqa: E402
from so_nho.kho import connect, import_sales  # noqa: E402
from so_nho.mo_hinh import Sale  # noqa: E402

rng = random.Random(2027)
N = 60_000
sales = [Sale(f"HM{rng.randint(1, 38):02d}", f"T{i:06d}",
              date(2026, 9, 1) + timedelta(days=rng.randrange(122)),
              rng.choice(["Sách", "Vở, bút", "Lịch 2027", "Thiệp"]),
              rng.randrange(5_000, 500_000, 1_000)) for i in range(N)]

with tempfile.TemporaryDirectory() as tmp:
    conn = connect(Path(tmp) / "do.sqlite3")
    t0 = time.perf_counter()
    first = import_sales(conn, sales)
    t1 = time.perf_counter()
    again = import_sales(conn, sales)
    t2 = time.perf_counter()
    print("Lần 1:", first, "| lần 2:", again)
    print(f"Nhập lần 1 dưới 10 giây: {t1 - t0 < 10}")
    print(f"Nhập lại dưới 10 giây: {t2 - t1 < 10}; "
          f"chênh lệch giữa hai lần không quá 3 lần: {max(t1 - t0, t2 - t1) / min(t1 - t0, t2 - t1) < 3}")

    plan = conn.execute(
        "EXPLAIN QUERY PLAN SELECT store_id, sold_on, category, amount_vnd FROM sales "
        "WHERE sold_on >= ? AND sold_on < ? ORDER BY sold_on, store_id, txn_id",
        ("2026-12-01", "2027-01-01")).fetchall()
    print("Kế hoạch báo cáo:", [row[3] for row in plan])

    t3 = time.perf_counter()
    report = monthly_report(conn, "2026-12")
    t4 = time.perf_counter()
    print("Tháng 12:", report["so_giao_dich"], "giao dịch,",
          f"{report['tong_vnd']:,}".replace(",", "."), "VND")
    print(f"Báo cáo tháng dưới 1 giây: {t4 - t3 < 1}")
    conn.close()

one = sales[0]
as_dict = {"store_id": one.store_id, "txn_id": one.txn_id, "sold_on": one.sold_on,
           "category": one.category, "amount_vnd": one.amount_vnd}
print("Sale có __dict__ không?", hasattr(one, "__dict__"))
print("sys.getsizeof: Sale(slots) =", sys.getsizeof(one), "byte; dict =", sys.getsizeof(as_dict), "byte")
