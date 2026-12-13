"""Góc chuyên sâu: điều khiển luồng nhìn từ bytecode, và chi phí của ba cách rẽ nhánh.

- dis cho thấy for/else, and/or và match đều biên dịch thành các lệnh nhảy.
- match/case KHÔNG phải bảng nhảy (jump table): các case được thử lần lượt.
- So sánh if/elif, dict dispatch và match khi có 40 nhánh (in tỉ lệ, làm tròn).
"""
import dis
import timeit
from collections import Counter


def tim_am(xs: list[int]) -> int | None:
    for x in xs:
        if x < 0:
            break
    else:
        return None
    return x


def dem_lenh(ham) -> Counter[str]:
    return Counter(ins.opname for ins in dis.get_instructions(ham))


print("1) Các lệnh bytecode của tim_am (for ... else):")
for ins in dis.get_instructions(tim_am):
    if ins.opname in {"GET_ITER", "FOR_ITER", "POP_JUMP_IF_TRUE", "POP_JUMP_IF_FALSE",
                      "JUMP_BACKWARD", "END_FOR", "RETURN_VALUE"}:
        print(f"   {ins.opname:<18} {ins.argrepr}")

# Sinh hàm 40 nhánh theo ba kiểu bằng exec để so sánh công bằng.
N = 40
nhanh_if = "def theo_if(k):\n" + "".join(
    f"    {'if' if i == 0 else 'elif'} k == {i}: return {i * 10}\n" for i in range(N)
) + "    return -1\n"
nhanh_match = "def theo_match(k):\n    match k:\n" + "".join(
    f"        case {i}: return {i * 10}\n" for i in range(N)
) + "        case _: return -1\n"
ns: dict = {}
exec(nhanh_if + nhanh_match, ns)
theo_if, theo_match = ns["theo_if"], ns["theo_match"]
BANG = {i: i * 10 for i in range(N)}


def theo_dict(k: int) -> int:
    return BANG.get(k, -1)


print(f"\n2) Số lệnh COMPARE_OP: if/elif = {dem_lenh(theo_if)['COMPARE_OP']}, "
      f"match = {dem_lenh(theo_match)['COMPARE_OP']}, dict = {dem_lenh(theo_dict)['COMPARE_OP']}")

assert all(theo_if(k) == theo_match(k) == theo_dict(k) for k in range(-1, N + 1))


def do(ham, k: int) -> float:
    return min(timeit.repeat("ham(k)", globals={"ham": ham, "k": k}, number=200_000, repeat=7))


print("\n3) Thời gian tương đối (đo trên máy tác giả, lấy min của 7 lần):")
for k, mo_ta in [(0, "khóa khớp nhánh đầu"), (N - 1, "khóa khớp nhánh cuối")]:
    t_dict = do(theo_dict, k)
    ti_le_if = do(theo_if, k) / t_dict
    ti_le_match = do(theo_match, k) / t_dict
    for ten, ti_le in [("if/elif", ti_le_if), ("match  ", ti_le_match)]:
        if ti_le < 1.3:
            nhan = "ngang hoặc nhanh hơn dict"
        elif ti_le >= 3:
            nhan = "chậm hơn dict từ 3 lần trở lên"
        else:
            nhan = "chậm hơn dict một chút"
        print(f"   {mo_ta:<22} {ten}: {nhan}")
