"""Kiểu dữ liệu và ngoại lệ dùng chung — tầng không phụ thuộc gì khác trong gói."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

MAX_AMOUNT = 1_000_000_000  # một giao dịch không vượt 1 tỷ VND


class InputError(ValueError):
    """Dữ liệu đầu vào sai; người dùng sửa file rồi chạy lại được."""


class ConflictError(InputError):
    """Cùng (cửa hàng, mã giao dịch) nhưng khác nội dung với bản đã lưu."""


@dataclass(frozen=True, slots=True)
class Sale:
    store_id: str
    txn_id: str
    sold_on: date
    category: str
    amount_vnd: int

    def as_row(self) -> tuple[str, str, str, str, int]:
        return (self.store_id, self.txn_id, self.sold_on.isoformat(), self.category,
                self.amount_vnd)
