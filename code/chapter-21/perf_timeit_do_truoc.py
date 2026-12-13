"""Đo trước khi sửa: timeit.repeat + lấy min, so sánh hai cách làm cùng một việc.
In tỉ lệ theo ngưỡng (không in mili giây) để output ổn định trên mọi máy."""
from __future__ import annotations

import timeit


def do(stmt: str, setup: str = "", so_lan: int = 5) -> float:
    """Thời gian TỐT NHẤT cho một lần chạy stmt (giây).

    autorange() tự chọn số vòng lặp sao cho mỗi lần đo >= 0,2 s; repeat() lặp lại
    vài lần; lấy min vì nhiễu (máy bận, GC, tần số CPU) chỉ có thể làm chậm đi."""
    t = timeit.Timer(stmt, setup=setup, globals=globals())
    so_vong, _ = t.autorange()
    return min(t.repeat(repeat=so_lan, number=so_vong)) / so_vong


MA = [f"GD{i:07d}" for i in range(10_000)]
TAP = set(MA)
CAN_TIM = "GD0009999"                          # phần tử cuối: trường hợp xấu nhất cho list


def noi_bang_cong(n: int) -> str:
    s = ""
    for i in range(n):
        s += f"{i},"
    return s


def noi_bang_join(n: int) -> str:
    return ",".join([str(i) for i in range(n)]) + ","


if __name__ == "__main__":
    t_list = do("CAN_TIM in MA")
    t_set = do("CAN_TIM in TAP")
    print("`in` trên list 10.000 phần tử chậm hơn set ít nhất 100 lần:", t_list / t_set >= 100)

    t_cong = do("noi_bang_cong(10_000)", so_lan=3)
    t_join = do("noi_bang_join(10_000)", so_lan=3)
    print("Hai cách nối chuỗi cho cùng kết quả:", noi_bang_cong(500) == noi_bang_join(500))
    print("join nhanh hơn += nhưng chưa tới 10 lần:", 1 < t_cong / t_join < 10)

    t_tong_py = do("sum([x * x for x in range(1000)])")
    t_tong_gen = do("sum(x * x for x in range(1000))")
    print("List comprehension và generator chênh nhau dưới 2 lần:",
          max(t_tong_py, t_tong_gen) / min(t_tong_py, t_tong_gen) < 2)
