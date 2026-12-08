# ch02.py
from decimal import Decimal, ROUND_HALF_UP

gross = Decimal("105.75")
rate = Decimal("0.075")
tax = (gross * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
print(f"{tax:.2f}")  # 7.93
print(int("45000") + 25000)  # 70000
