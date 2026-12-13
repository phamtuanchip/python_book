"""Kiểm thử kiểu unittest (thư viện chuẩn): lớp TestCase, setUp, assertEqual, assertRaises.

Chạy bộ test ngay trong file và in kết quả ra stdout (thời gian chạy được che đi
để output tất định).
"""
import io
import re
import unittest
from decimal import Decimal

from _bao_cao_ch13 import parse_ngay, parse_so_tien


class KiemTraSoTien(unittest.TestCase):
    def setUp(self) -> None:  # chạy lại trước MỖI phương thức test_*
        self.dong = ["45.000", "25.000", "30000"]

    def test_cong_ba_dong(self) -> None:
        self.assertEqual(sum(map(parse_so_tien, self.dong)), 100_000)

    def test_khong_dung_float(self) -> None:
        self.assertNotEqual(0.1 + 0.2, 0.3)  # lý do Chương 3 chọn Decimal/int
        self.assertEqual(Decimal("0.1") + Decimal("0.2"), Decimal("0.3"))

    def test_so_am_bi_tu_choi(self) -> None:
        with self.assertRaises(ValueError):
            parse_so_tien("-100")


class KiemTraNgay(unittest.TestCase):
    def test_ngay_31_thang_2(self) -> None:
        with self.assertRaisesRegex(ValueError, "must be in range"):
            parse_ngay("31/02/2026")

    def test_sai_co_chu_dich(self) -> None:
        # Test này CỐ Ý sai để xem unittest báo lỗi thế nào.
        self.assertEqual(parse_so_tien("1.250.000"), 1_250_001)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromModule(__import__("__main__"))
    buf = io.StringIO()
    ket_qua = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
    text = re.sub(r"in \d+\.\d+s", "in <thời gian>s", buf.getvalue())
    text = re.sub(r'File ".*?([^\\/]+\.py)"', r'File "\1"', text)
    print(text)
    print("Số test:", ket_qua.testsRun, "| hỏng:", len(ket_qua.failures),
          "| lỗi:", len(ket_qua.errors))
