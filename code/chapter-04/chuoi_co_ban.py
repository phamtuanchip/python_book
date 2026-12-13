"""str là dãy bất biến các điểm mã Unicode: cắt lát, tìm kiếm, tách, ghép.

Dữ liệu mẫu là một dòng xuất từ máy POS của cửa hàng số 17 (hư cấu).
"""
line = "  A002 ; Vở, bút ; 25000 ; Cửa hàng 17  "

clean = line.strip()
print(repr(clean))
print("Độ dài (số ký tự):", len(clean))
print("Ký tự đầu/cuối   :", clean[0], clean[-1])
print("Cắt lát [0:4]     :", clean[:4], "| đảo ngược mã:", clean[:4][::-1])

fields = [part.strip() for part in clean.split(";")]
print("Các trường        :", fields)
txn_id, category, amount, store = fields
print("Chứa 'bút'?       :", "bút" in category, "| vị trí:", category.find("bút"))
print("Viết hoa          :", category.upper(), "| title():", store.title())
print("Thay thế          :", category.replace(", ", " & "))
print("Số hợp lệ?        :", amount.isdecimal(), "->", int(amount) + 45_000)
print("Ghép bằng join    :", " | ".join(fields))
print("removeprefix      :", store.removeprefix("Cửa hàng ").zfill(3))

try:
    clean[0] = "B"          # str bất biến
except TypeError as err:
    print("Không sửa tại chỗ :", err)
