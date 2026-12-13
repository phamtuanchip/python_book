"""Ghép chuỗi vào SQL mở cửa cho SQL injection; tham số hóa (dấu ?) đóng cửa đó.

Bảng giả lập danh sách cửa hàng Hoa Mai. Một "tên cửa hàng" độc hại được gõ vào ô tìm kiếm.
"""
import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE stores (id TEXT PRIMARY KEY, name TEXT NOT NULL, secret_note TEXT);
    INSERT INTO stores VALUES
        ('HM01', 'Hoa Mai Cầu Giấy', 'mật khẩu wifi: 12345678'),
        ('HM17', 'Hoa Mai Hà Đông', 'két sắt ở kho sau');
    """
)

user_input = "x' OR '1'='1"  # người dùng gõ vào ô tìm kiếm

# SAI: ghép chuỗi. Dấu nháy trong dữ liệu trở thành một phần của câu lệnh SQL.
unsafe_sql = f"SELECT id, secret_note FROM stores WHERE name = '{user_input}'"
print("Câu SQL sau khi ghép:", unsafe_sql)
print("Ghép chuỗi trả về:", conn.execute(unsafe_sql).fetchall())

# ĐÚNG: tham số kiểu "qmark". Giá trị đi riêng, không bao giờ được phân tích như SQL.
safe = conn.execute("SELECT id, secret_note FROM stores WHERE name = ?", (user_input,))
print("Tham số hóa trả về:", safe.fetchall())

# Tham số có tên (named style) dễ đọc hơn khi câu lệnh dài.
row = conn.execute(
    "SELECT id, name FROM stores WHERE id = :store_id", {"store_id": "HM17"}
).fetchone()
print("Tham số có tên:", row)

# Tham số chỉ thay được GIÁ TRỊ, không thay được tên bảng/cột.
try:
    conn.execute("SELECT * FROM ?", ("stores",))
except sqlite3.OperationalError as exc:
    print("Không tham số hóa được tên bảng:", exc)

# Muốn chọn cột động: dùng danh sách trắng (allowlist), không ghép thẳng.
ALLOWED_SORT = {"id", "name"}
sort_by = "name"
if sort_by not in ALLOWED_SORT:
    raise ValueError("cột sắp xếp không hợp lệ")
print("Sắp theo tên:", [r[0] for r in conn.execute(f"SELECT id FROM stores ORDER BY {sort_by}")])
conn.close()
