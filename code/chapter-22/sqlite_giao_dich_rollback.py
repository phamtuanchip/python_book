"""Transaction: hoặc tất cả các câu INSERT được ghi, hoặc không câu nào.

Dùng autocommit=False (từ Python 3.12) để hành vi transaction rõ ràng theo PEP 249,
và "with conn:" để commit khi khối kết thúc êm, rollback khi có ngoại lệ.
"""
import sqlite3

conn = sqlite3.connect(":memory:", autocommit=False)
conn.execute(
    "CREATE TABLE sales (txn_id TEXT PRIMARY KEY, amount_vnd INTEGER NOT NULL "
    "CHECK (amount_vnd > 0))"
)
conn.commit()


def count_rows() -> int:
    return conn.execute("SELECT count(*) FROM sales").fetchone()[0]


# Lượt nhập 1: hợp lệ hoàn toàn.
with conn:
    conn.execute("INSERT INTO sales VALUES ('A001', 45000)")
    conn.execute("INSERT INTO sales VALUES ('A002', 25000)")
print("Sau lượt 1:", count_rows(), "dòng; đang trong transaction?", conn.in_transaction)

# Lượt nhập 2: dòng thứ hai vi phạm CHECK -> cả lượt bị hủy, kể cả dòng A003 hợp lệ.
try:
    with conn:
        conn.execute("INSERT INTO sales VALUES ('A003', 30000)")
        print("  Giữa lượt 2, kết nối này thấy:", count_rows(), "dòng")
        conn.execute("INSERT INTO sales VALUES ('A004', -5)")
except sqlite3.IntegrityError as exc:
    print("Lượt 2 lỗi:", exc)
print("Sau lượt 2:", count_rows(), "dòng (A003 đã bị rollback)")

# Savepoint: hủy một phần nhỏ bên trong transaction lớn.
with conn:
    conn.execute("INSERT INTO sales VALUES ('A005', 10000)")
    conn.execute("SAVEPOINT tung_dong")
    try:
        conn.execute("INSERT INTO sales VALUES ('A001', 99000)")  # trùng khóa
    except sqlite3.IntegrityError:
        conn.execute("ROLLBACK TO tung_dong")
        print("Bỏ riêng dòng trùng A001, giữ A005")
    conn.execute("RELEASE tung_dong")
print("Cuối cùng:", [r[0] for r in conn.execute("SELECT txn_id FROM sales ORDER BY txn_id")])
conn.close()
