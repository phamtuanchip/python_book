# ch06.py
from dataclasses import dataclass
from datetime import date

@dataclass(frozen=True)
class Sale:
    txn_id: str
    sold_on: date
    amount_vnd: int

    def describe(self) -> str:
        return f"{self.txn_id}: {self.sold_on:%d/%m/%Y} - {self.amount_vnd:,} VND"

if __name__ == "__main__":
    print(Sale("A1", date(2026, 12, 1), 45_000).describe())
