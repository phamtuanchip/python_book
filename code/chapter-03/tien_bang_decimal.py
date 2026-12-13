"""Tiền tệ: cộng bằng float là sai dần; Decimal tạo từ chuỗi thì đúng tuyệt đối.

Mô phỏng lỗi Lan gặp: cộng 0,1 triệu đồng mười lần bằng float không ra 1,0.
Sau đó tính VAT 8% có làm tròn theo quy tắc nghiệp vụ (ROUND_HALF_UP).
"""
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal, localcontext


def sum_float(n: int) -> float:
    total = 0.0
    for _ in range(n):
        total += 0.1
    return total


def sum_decimal(n: int) -> Decimal:
    return sum((Decimal("0.1") for _ in range(n)), start=Decimal(0))


def vat(amount: Decimal, rate: str = "0.08", rounding: str = ROUND_HALF_UP) -> Decimal:
    """Thuế trên một hóa đơn, làm tròn tới đồng."""
    return (amount * Decimal(rate)).quantize(Decimal("1"), rounding=rounding)


if __name__ == "__main__":
    print("float  x10 :", sum_float(10), "| == 1.0 ?", sum_float(10) == 1.0)
    print("Decimal x10:", sum_decimal(10), "| == 1 ?", sum_decimal(10) == 1)

    print("Decimal('0.1'):", Decimal("0.1"))
    print("Decimal(0.1)  :", Decimal(0.1))     # mang theo sai số của float!

    print("VAT 8% của 70000:", vat(Decimal("70000")))
    # Thuế 10%: số tiền tận cùng bằng 5 cho ra đúng nửa đồng -> hai quy tắc khác nhau.
    for amount in ("31245", "31255"):
        up = vat(Decimal(amount), "0.10")
        even = vat(Decimal(amount), "0.10", ROUND_HALF_EVEN)
        print(f"VAT 10% của {amount}: HALF_UP={up}  HALF_EVEN={even}")

    with localcontext() as ctx:
        ctx.prec = 6                           # độ chính xác = số chữ số có nghĩa
        print("1/7 với prec=6:", Decimal(1) / Decimal(7))
