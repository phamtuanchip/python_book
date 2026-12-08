# ch04.py
raw_amounts = ["45000", "", "-5", "25000"]
valid, rejected = [], []
for line_no, raw in enumerate(raw_amounts, start=2):
    value = raw.strip()
    if not value.isascii() or not value.isdecimal():
        rejected.append(line_no)
        continue
    amount = int(value)
    if amount <= 0:
        rejected.append(line_no)
    else:
        valid.append(amount)
print(sum(valid), rejected)  # 70000 [3, 4]
