# ch07.py
import csv
import io
import json

sample = 'txn_id,category,amount_vnd\nA1,"Vở, bút",45000\n'
with io.StringIO(sample, newline="") as source:
    reader = csv.DictReader(source, strict=True)
    rows = [{"id": r["txn_id"], "category": r["category"], "amount_vnd": int(r["amount_vnd"])}
            for r in reader]
print(json.dumps(rows, ensure_ascii=False))
