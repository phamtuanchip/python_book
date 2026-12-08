# ch03.py
records = [("A1", "sach", 45000), ("A2", "but", 25000), ("A1", "sach", 45000)]
seen, totals = set(), {}
for txn_id, category, amount in records:
    if txn_id in seen:
        continue
    seen.add(txn_id)
    totals[category] = totals.get(category, 0) + amount
print(sorted(totals.items()))
