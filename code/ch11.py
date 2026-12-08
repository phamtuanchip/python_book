# ch11.py
from contextlib import closing
import sqlite3

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE sales(id TEXT PRIMARY KEY, amount INTEGER NOT NULL)")
    with db:
        db.execute("INSERT INTO sales VALUES (?, ?)", ("A1", 45000))
    try:
        with db:
            db.execute("INSERT INTO sales VALUES (?, ?)", ("A2", 25000))
            db.execute("INSERT INTO sales VALUES (?, ?)", ("A1", 50000))
    except sqlite3.IntegrityError:
        print("Rollback:", db.execute("SELECT id FROM sales ORDER BY id").fetchall())
