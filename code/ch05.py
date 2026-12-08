# ch05.py
def subtotal(unit_price: int, quantity: int, *, discount_vnd: int = 0) -> int:
    if unit_price < 0 or quantity < 1 or discount_vnd < 0:
        raise ValueError("Đơn giá, số lượng hoặc giảm giá không hợp lệ")
    amount = unit_price * quantity
    if discount_vnd > amount:
        raise ValueError("Giảm giá vượt giá trị đơn")
    return amount - discount_vnd

print(subtotal(25_000, 3, discount_vnd=5_000))  # 70000
