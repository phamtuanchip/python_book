"""Test CLI như test một hàm: gọi main(argv), bắt stdout/stderr bằng capsys."""
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tong_hop_doanh_thu" / "src"))

from tong_hop_doanh_thu.cli import main  # noqa: E402

SALES = HERE.parent / "data" / "sales.csv"


def test_tong_thang_12(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["tong", str(SALES), "--thang", "2026-12"]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "TỔNG\t70000"


def test_kiem_tra_bao_loi_ra_stderr(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    bad = tmp_path / "x.csv"
    bad.write_text("txn_id,sold_on,category,amount_vnd\nB1,2026-12-01,Sách,1.000\n", encoding="utf-8")
    assert main(["kiem-tra", str(bad)]) == 1
    captured = capsys.readouterr()
    assert captured.out == "1 lỗi\n"
    assert "x.csv:2" in captured.err


@pytest.mark.parametrize("argv", [[], ["tong"], ["xoa-het"]])
def test_sai_cu_phap_thoat_ma_2(argv: list[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2
