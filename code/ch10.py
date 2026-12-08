# ch10.py
import unittest
from datetime import date

class DateTests(unittest.TestCase):
    def test_accepts_leap_day(self):
        self.assertEqual(date.fromisoformat("2024-02-29").day, 29)

    def test_rejects_non_leap_day(self):
        with self.assertRaises(ValueError):
            date.fromisoformat("2025-02-29")

if __name__ == "__main__":
    unittest.main()
