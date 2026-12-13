"""Kiểm thử bộ xử lý lệnh dùng match/case."""
import pytest

from dieukhien_match_lenh import GiaoDich, xu_ly


@pytest.mark.parametrize(
    ("lenh", "mong_doi"),
    [
        (["tong"], "tính tổng toàn chuỗi"),
        (["tong", "05"], "tính tổng cửa hàng số 5"),
        (["nhap"], "không hiểu lệnh kiểu list"),
        (["quit"], "thoát"),
        ({"loai": "hoan_tien", "ma": "X1"}, "hoàn tiền cho giao dịch X1"),
        (GiaoDich("Z9", 10, 23), "Z9 thuộc cửa hàng 23 (đang được kiểm toán)"),
        ((), "không hiểu lệnh kiểu tuple"),
    ],
)
def test_xu_ly(lenh: object, mong_doi: str) -> None:
    assert xu_ly(lenh) == mong_doi


def test_chuoi_khong_phai_sequence_pattern() -> None:
    # str không bao giờ khớp mẫu dãy ["tong"], dù "tong" là một chuỗi.
    assert xu_ly("tong").startswith("chuỗi thô")
