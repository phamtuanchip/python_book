"""Nhập idempotent: chạy lại cùng một file bao nhiêu lần, dữ liệu vẫn như chạy một lần.

Khóa duy nhất (store_id, txn_id) + INSERT ... ON CONFLICT DO NOTHING ... RETURNING
cho biết chính xác dòng nào mới được ghi. Dòng trùng khóa nhưng KHÁC nội dung là
xung đột thật: phải báo lỗi và hủy cả lượt, không được lặng lẽ bỏ qua.
"""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS sales (
    store_id   TEXT    NOT NULL,
    txn_id     TEXT    NOT NULL,
    sold_on    TEXT    NOT NULL,
    amount_vnd INTEGER NOT NULL,
    UNIQUE (store_id, txn_id)
)
"""
INSERT = """
INSERT INTO sales (store_id, txn_id, sold_on, amount_vnd) VALUES (?, ?, ?, ?)
ON CONFLICT (store_id, txn_id) DO NOTHING
RETURNING txn_id
"""

type Row = tuple[str, str, str, int]


class ConflictError(Exception):
    """Cùng khóa nhưng khác nội dung."""


def open_db(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path, autocommit=False)
    conn.execute(SCHEMA)
    conn.commit()
    return conn


def import_rows(conn: sqlite3.Connection, rows: list[Row]) -> dict[str, int]:
    inserted = duplicates = 0
    with conn:  # một lượt nhập = một transaction
        for row in rows:
            if conn.execute(INSERT, row).fetchone() is not None:
                inserted += 1
                continue
            old = conn.execute(
                "SELECT store_id, txn_id, sold_on, amount_vnd FROM sales "
                "WHERE store_id = ? AND txn_id = ?", row[:2]).fetchone()
            if old != row:
                raise ConflictError(f"{row[0]}/{row[1]}: đã có {old[2:]}, file mới ghi {row[2:]}")
            duplicates += 1
    return {"inserted": inserted, "duplicates": duplicates}


def main() -> None:
    conn = open_db()
    file_hm01: list[Row] = [
        ("HM01", "A001", "2026-12-01", 45000),
        ("HM01", "A002", "2026-12-02", 25000),
        ("HM01", "A003", "2027-01-01", 30000),
    ]
    # Cửa hàng 17 cũng có mã A001: không trùng vì khóa gồm cả store_id.
    file_hm17: list[Row] = [("HM17", "A001", "2026-12-05", 120000)]

    print("Lần 1 HM01:", import_rows(conn, file_hm01))
    print("Lần 2 HM01:", import_rows(conn, file_hm01))
    print("HM17      :", import_rows(conn, file_hm17))

    edited = [("HM01", "A004", "2026-12-20", 5000), ("HM01", "A002", "2026-12-02", 52000)]
    try:
        import_rows(conn, edited)
    except ConflictError as exc:
        print("Xung đột :", exc)

    total = conn.execute(
        "SELECT count(*), sum(amount_vnd) FROM sales "
        "WHERE sold_on >= '2026-12-01' AND sold_on < '2027-01-01'").fetchone()
    print("Tháng 12/2026:", total[0], "giao dịch, tổng", f"{total[1]:,}".replace(",", "."), "VND")
    print("A004 có bị ghi dở không?",
          conn.execute("SELECT count(*) FROM sales WHERE txn_id = 'A004'").fetchone()[0])
    conn.close()


if __name__ == "__main__":
    main()
