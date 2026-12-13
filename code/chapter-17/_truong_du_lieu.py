"""Module phụ trợ cho Chương 17: descriptor kiểm tra dữ liệu dùng lại được."""
from __future__ import annotations

from decimal import Decimal
from typing import Any


class Truong:
    """Descriptor dữ liệu (data descriptor): có cả __get__ và __set__.

    Giá trị thật được cất trong __dict__ của từng instance dưới tên riêng,
    nên mỗi đối tượng có dữ liệu riêng dù descriptor chỉ có một bản trên lớp.
    """

    def __set_name__(self, owner: type, name: str) -> None:
        # Python tự gọi hàm này lúc tạo lớp: ta biết được tên thuộc tính.
        self.ten = name
        self.ten_luu = "_" + name

    def __get__(self, obj: Any, objtype: type | None = None) -> Any:
        if obj is None:          # truy cập qua lớp: trả về chính descriptor
            return self
        return obj.__dict__[self.ten_luu]

    def __set__(self, obj: Any, value: Any) -> None:
        obj.__dict__[self.ten_luu] = self.kiem_tra(value)

    def kiem_tra(self, value: Any) -> Any:
        return value


class ChuoiKhongRong(Truong):
    def kiem_tra(self, value: Any) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{self.ten}: phải là chuỗi không rỗng, nhận {value!r}")
        return value.strip()


class SoTienVND(Truong):
    """Số tiền VND: Decimal nguyên, không âm."""

    def kiem_tra(self, value: Any) -> Decimal:
        if isinstance(value, float):
            raise TypeError(f"{self.ten}: không nhận float (xem Chương 3), nhận {value!r}")
        so = Decimal(value)
        if so < 0 or so != so.to_integral_value():
            raise ValueError(f"{self.ten}: phải là số nguyên không âm, nhận {value!r}")
        return so


class SoLuong(Truong):
    def kiem_tra(self, value: Any) -> int:
        if type(value) is not int or value < 1:
            raise ValueError(f"{self.ten}: phải là int >= 1, nhận {value!r}")
        return value
