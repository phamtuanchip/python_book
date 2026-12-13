"""None nghĩa là "không có giá trị". Khi None lại là một giá trị hợp lệ, dùng sentinel.

`sentinel` là built-in mới từ Python 3.15 (PEP 661): tạo một đối tượng duy
nhất, có repr dễ đọc, dùng làm giá trị mặc định "chưa truyền gì".
"""
MISSING = sentinel("MISSING")

discounts: dict[str, int | None] = {"A001": 5_000, "A002": None}  # None = "đã hỏi, không giảm"


def discount_for(txn_id: str, default: int | None | MISSING = MISSING) -> int | None:
    value = discounts.get(txn_id, MISSING)
    if value is MISSING:
        if default is MISSING:
            raise KeyError(f"Chưa có thông tin giảm giá cho {txn_id}")
        return default
    return value


print("A001:", discount_for("A001"))
print("A002:", discount_for("A002"))            # None là dữ liệu thật
print("A003 có mặc định 0:", discount_for("A003", 0))
try:
    discount_for("A003")
except KeyError as err:
    print("A003 không mặc định:", err)

print("repr:", repr(MISSING), "| bool:", bool(MISSING), "| kiểu:", type(MISSING).__name__)

# 0, "", [] và None đều "falsy", nhưng chỉ None là None.
for value in (0, "", [], None):
    print(f"{value!r:>4}: not value={not value!s:<5} value is None={value is None}")
