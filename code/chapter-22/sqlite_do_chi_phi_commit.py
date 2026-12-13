"""Góc chuyên sâu: tiền ở đâu khi ghi vào SQLite từ Python?

Thí nghiệm 1: ghi 1.000 dòng vào file thật, commit sau mỗi dòng so với một transaction.
Thí nghiệm 2: trong bộ nhớ, vòng lặp execute() so với executemany() cho 100.000 dòng. In TỈ LỆ (số đo trên máy
tác giả dao động, chỉ thứ bậc là ổn định), rồi soi chi phí bộ nhớ của một dòng kết quả.
"""
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

N = 1_000
ROWS = [(f"T{i:05d}", 1000 + i) for i in range(N)]


def fresh(path: Path) -> sqlite3.Connection:
    path.unlink(missing_ok=True)
    conn = sqlite3.connect(path, autocommit=True)
    conn.execute("PRAGMA synchronous=FULL")  # mặc định khi journal_mode=DELETE
    conn.execute("CREATE TABLE sales (txn_id TEXT PRIMARY KEY, amount_vnd INTEGER)")
    return conn


def per_row_commit(conn: sqlite3.Connection) -> None:
    for row in ROWS:  # autocommit=True: mỗi execute là một transaction riêng
        conn.execute("INSERT INTO sales VALUES (?, ?)", row)


def one_tx_many(conn: sqlite3.Connection) -> None:
    conn.execute("BEGIN")
    conn.executemany("INSERT INTO sales VALUES (?, ?)", ROWS)
    conn.execute("COMMIT")


with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "do.sqlite3"
    times = {}
    for fn in (per_row_commit, one_tx_many):
        conn = fresh(path)
        start = time.perf_counter()
        fn(conn)
        times[fn.__name__] = time.perf_counter() - start
        assert conn.execute("SELECT count(*) FROM sales").fetchone()[0] == N
        conn.close()

    base = times["one_tx_many"]
    print(f"commit từng dòng chậm hơn executemany ít nhất 20 lần: {times['per_row_commit'] / base >= 20}")

    big = [(f"T{i:06d}", i) for i in range(100_000)]
    loop_t = many_t = float("inf")
    for _ in range(3):  # lấy lần nhanh nhất để giảm nhiễu
        mem = sqlite3.connect(":memory:", autocommit=True)
        mem.execute("CREATE TABLE sales (txn_id TEXT, amount_vnd INTEGER)")
        mem.execute("BEGIN")
        start = time.perf_counter()
        for row in big:
            mem.execute("INSERT INTO sales VALUES (?, ?)", row)
        loop_t = min(loop_t, time.perf_counter() - start)
        mem.execute("DELETE FROM sales")
        start = time.perf_counter()
        mem.executemany("INSERT INTO sales VALUES (?, ?)", big)
        many_t = min(many_t, time.perf_counter() - start)
        mem.execute("COMMIT")
        mem.close()
    print(f"vòng lặp execute chậm hơn executemany: {loop_t > many_t}")

    conn = sqlite3.connect(path)
    plain = conn.execute("SELECT txn_id, amount_vnd FROM sales LIMIT 1").fetchone()
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT txn_id, amount_vnd FROM sales LIMIT 1").fetchone()
    print("tuple:", type(plain).__name__, sys.getsizeof(plain), "byte")
    print("Row  :", type(row).__name__, sys.getsizeof(row), "byte; truy cập theo tên:", row["amount_vnd"])
    print("Row giữ tham chiếu tới tuple dữ liệu; getsizeof chỉ đo lớp vỏ:",
          sys.getsizeof(row) < sys.getsizeof(plain) + sum(map(sys.getsizeof, plain)))
    conn.close()
