# compare.py
sales = [45_000, -1, 25_000]
total = 0
for sale in sales:
    if sale > 0:
        total += sale
print(total)
