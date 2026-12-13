"""Chỉ mục và EXPLAIN QUERY PLAN: nhìn SQLite định làm gì trước khi đo nó làm nhanh hay chậm.

Sinh 200.000 giao dịch giả (seed cố định) cho 38 cửa hàng, rồi so kế hoạch truy vấn
"doanh thu cửa hàng HM17 tháng 12" trước và sau khi tạo chỉ mục.
"""
import random
import sqlite3
import time

rng = random.Random(2027)
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE sales (store_id TEXT, txn_id TEXT, sold_on TEXT, amount_vnd INTEGER)")
rows = (
    (f"HM{rng.randint(1, 38):02d}", f"T{i:07d}",
     f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}", rng.randrange(5000, 500000, 500))
    for i in range(200_000)
)
with conn:
    conn.executemany("INSERT INTO sales VALUES (?, ?, ?, ?)", rows)

QUERY = ("SELECT sum(amount_vnd) FROM sales "
         "WHERE store_id = ? AND sold_on >= ? AND sold_on < ?")
ARGS = ("HM17", "2026-12-01", "2027-01-01")


def plan() -> list[str]:
    return [r[3] for r in conn.execute("EXPLAIN QUERY PLAN " + QUERY, ARGS)]


def best_time(repeat: int = 20) -> float:
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        conn.execute(QUERY, ARGS).fetchone()
        best = min(best, time.perf_counter() - start)
    return best


print("Kết quả:", conn.execute(QUERY, ARGS).fetchone()[0])
print("Chưa có chỉ mục:", plan())
before = best_time()

conn.execute("CREATE INDEX idx_sales_store_day ON sales (store_id, sold_on)")
print("Có chỉ mục     :", plan())
after = best_time()

# Chỉ mục phủ (covering index): chứa luôn amount_vnd, không phải quay lại bảng.
conn.execute("DROP INDEX idx_sales_store_day")
conn.execute("CREATE INDEX idx_sales_cover ON sales (store_id, sold_on, amount_vnd)")
print("Chỉ mục phủ    :", plan())
covered = best_time()

# Bọc cột trong hàm làm chỉ mục vô dụng cho điều kiện đó.
bad = conn.execute(
    "EXPLAIN QUERY PLAN SELECT sum(amount_vnd) FROM sales "
    "WHERE store_id = 'HM17' AND substr(sold_on, 1, 7) = '2026-12'").fetchall()
print("Bọc cột bằng substr:", [r[3] for r in bad])

print(f"Có chỉ mục nhanh hơn quét bảng ít nhất 10 lần: {before / after >= 10}")
print(f"Chỉ mục phủ không chậm hơn chỉ mục thường quá 2 lần: {covered <= after * 2}")
conn.close()
