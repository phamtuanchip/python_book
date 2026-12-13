"""Autograd tí hon: đạo hàm ngược tự động bằng data model của Python.

PyTorch ghi lại "đồ thị tính toán" khi ta viết biểu thức bình thường, rồi
.backward() đi ngược đồ thị theo quy tắc chuỗi. Ở đây ta dựng lại ý tưởng đó
trong ~50 dòng nhờ __add__, __mul__ (xem Chương 15) và so với đạo hàm số.
"""
from __future__ import annotations

import math
from collections.abc import Callable


class Value:
    """Một số vô hướng biết mình được tạo ra từ phép tính nào."""

    __slots__ = ("data", "grad", "_parents", "_backward", "op")

    def __init__(self, data: float, parents: tuple[Value, ...] = (), op: str = "") -> None:
        self.data = data
        self.grad = 0.0
        self._parents = parents
        self._backward: Callable[[], None] = lambda: None
        self.op = op

    def __add__(self, other: Value | float) -> Value:
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other), "+")

        def _backward() -> None:
            self.grad += out.grad
            other.grad += out.grad
        out._backward = _backward
        return out

    def __mul__(self, other: Value | float) -> Value:
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other), "*")

        def _backward() -> None:
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad
        out._backward = _backward
        return out

    __radd__ = __add__
    __rmul__ = __mul__

    def tanh(self) -> Value:
        t = math.tanh(self.data)
        out = Value(t, (self,), "tanh")

        def _backward() -> None:
            self.grad += (1 - t * t) * out.grad
        out._backward = _backward
        return out

    def backward(self) -> None:
        # Sắp xếp tô-pô rồi đi ngược: nút sinh sau được xử lý trước.
        order: list[Value] = []
        seen: set[int] = set()

        def build(v: Value) -> None:
            if id(v) not in seen:
                seen.add(id(v))
                for p in v._parents:
                    build(p)
                order.append(v)
        build(self)
        self.grad = 1.0
        for v in reversed(order):
            v._backward()


def f(w: float, x: float, b: float) -> float:
    return math.tanh(w * x + b) * 3.0


w, x, b = Value(0.7), Value(-1.5), Value(0.4)
out = (w * x + b).tanh() * 3.0
out.backward()
print(f"out = {out.data:.6f}")
print(f"dout/dw = {w.grad:.6f}  dout/dx = {x.grad:.6f}  dout/db = {b.grad:.6f}")

# Kiểm tra bằng đạo hàm số (sai phân trung tâm).
h = 1e-6
dw = (f(0.7 + h, -1.5, 0.4) - f(0.7 - h, -1.5, 0.4)) / (2 * h)
db = (f(0.7, -1.5, 0.4 + h) - f(0.7, -1.5, 0.4 - h)) / (2 * h)
print(f"Đạo hàm số: dw = {dw:.6f}  db = {db:.6f}")
print("Khớp autograd:", abs(dw - w.grad) < 1e-6 and abs(db - b.grad) < 1e-6)
