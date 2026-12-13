"""Fixture dùng chung cho mọi test trong code/chapter-13 (pytest tự nạp file này)."""
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"


@pytest.fixture
def file_sales_mau() -> Path:
    """File mẫu của sách: 3 giao dịch, tháng 12/2026 tổng 70.000 đ."""
    return DATA


@pytest.fixture
def file_csv_tam(tmp_path: Path):
    """Fixture "nhà máy": trả về hàm tạo file CSV tạm theo các dòng truyền vào."""
    def tao(*dong: str) -> Path:
        p = tmp_path / "giao_dich.csv"
        p.write_text("txn_id,sold_on,category,amount_vnd\n" + "\n".join(dong) + "\n",
                     encoding="utf-8")
        return p
    return tao
