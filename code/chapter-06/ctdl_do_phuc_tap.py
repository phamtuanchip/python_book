"""Góc chuyên sâu: độ phức tạp đo được bằng timeit (in tỉ lệ, làm tròn theo bậc).

1. Tìm phần tử: list O(n) vs set O(1).
2. Chèn đầu: list.insert(0, x) O(n) vs deque.appendleft O(1).
3. Băm tệ: mọi khóa cùng hash -> dict suy biến thành dò tuần tự O(n).
"""
import timeit
from collections import deque


def bac(ti_le: float) -> str:
    """Làm tròn tỉ lệ về bậc để output ổn định giữa các lần chạy."""
    for nguong in (1000, 100, 10, 3):
        if ti_le >= nguong:
            return f"trên {nguong} lần"
    return "dưới 3 lần"


def do(stmt: str, ns: dict, number: int) -> float:
    return min(timeit.repeat(stmt, globals=ns, number=number, repeat=5))


N = 100_000
ma_list = [f"A{i:06d}" for i in range(N)]
ma_set = set(ma_list)
ns = {"ma_list": ma_list, "ma_set": ma_set, "can_tim": ma_list[-1]}
t_list = do("can_tim in ma_list", ns, 200)
t_set = do("can_tim in ma_set", ns, 200)
print(f"1) 'in' với {N:,} mã: set nhanh hơn list {bac(t_list / t_set)}")

ns2 = {"deque": deque}
t_ins = do("xs = []\nfor i in range(10_000): xs.insert(0, i)", ns2, 3)
t_dq = do("xs = deque()\nfor i in range(10_000): xs.appendleft(i)", ns2, 3)
print(f"2) chèn đầu 10.000 lần: deque nhanh hơn list {bac(t_ins / t_dq)}")


class MaTot:
    """Khóa có hash phân tán tốt (dùng hash của int)."""
    __slots__ = ("v",)

    def __init__(self, v: int) -> None:
        self.v = v

    def __hash__(self) -> int:
        return hash(self.v)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, type(self)) and self.v == other.v


class MaTe(MaTot):
    """Khóa có hash hằng: mọi khóa va chạm cùng một chuỗi dò."""
    __slots__ = ()

    def __hash__(self) -> int:
        return 42


for n in (100, 4000):
    t_tot = do("{k: 1 for k in ks}", {"ks": [MaTot(i) for i in range(n)]}, 3)
    t_te = do("{k: 1 for k in ks}", {"ks": [MaTe(i) for i in range(n)]}, 3)
    print(f"3) dựng dict {n:>5,} khóa: hash hằng chậm hơn {bac(t_te / t_tot)}")

print("\nhash(-1) == hash(-2):", hash(-1) == hash(-2), "(-1 dành cho báo lỗi trong C API)")
print("hash(1) == hash(1.0) == hash(True):", hash(1) == hash(1.0) == hash(True))
print("vì thế {1: 'a', 1.0: 'b', True: 'c'} =", {1: "a", 1.0: "b", True: "c"})
