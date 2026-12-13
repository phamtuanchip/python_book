"""WAL (write-ahead log): người đọc không chặn người ghi, và đọc trên một bản chụp nhất quán.

Hai kết nối tới cùng một file SQLite tạm: kết nối "báo cáo" mở transaction đọc,
trong lúc kết nối "nhập" ghi thêm và commit.
"""
import sqlite3
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    db_path = Path(tmp) / "so_nho.sqlite3"
    writer = sqlite3.connect(db_path, autocommit=True)
    print("journal_mode mặc định:", writer.execute("PRAGMA journal_mode").fetchone()[0])
    print("chuyển sang         :", writer.execute("PRAGMA journal_mode=WAL").fetchone()[0])
    writer.execute("PRAGMA synchronous=NORMAL")  # an toàn với WAL, ít fsync hơn FULL
    writer.execute("CREATE TABLE sales (txn_id TEXT PRIMARY KEY, amount_vnd INTEGER)")
    writer.execute("INSERT INTO sales VALUES ('A001', 45000), ('A002', 25000)")

    reader = sqlite3.connect(db_path, autocommit=True)
    reader.execute("BEGIN")  # transaction đọc: chụp trạng thái ở lần đọc đầu tiên
    print("Báo cáo thấy        :", reader.execute("SELECT sum(amount_vnd) FROM sales").fetchone()[0])

    # Người ghi KHÔNG phải đợi báo cáo đọc xong.
    writer.execute("INSERT INTO sales VALUES ('A003', 30000)")
    print("Người ghi đã commit; tổng mới:",
          writer.execute("SELECT sum(amount_vnd) FROM sales").fetchone()[0])
    print("Báo cáo vẫn thấy    :", reader.execute("SELECT sum(amount_vnd) FROM sales").fetchone()[0])
    reader.execute("COMMIT")
    print("Báo cáo đọc lại     :", reader.execute("SELECT sum(amount_vnd) FROM sales").fetchone()[0])

    print("File cạnh database  :", sorted(p.name for p in Path(tmp).iterdir()))
    reader.close()
    writer.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    writer.close()
    print("Sau khi đóng hết    :", sorted(p.name for p in Path(tmp).iterdir()))
