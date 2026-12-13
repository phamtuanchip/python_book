"""Sinh (trong bộ nhớ) file CSV hư cấu của cửa hàng số 17: 4.812 dòng,
dòng 4.812 có ngày 31/02. Seed cố định để output tất định."""
import random


def tao_csv_cua_hang_17(so_dong: int = 4_812, dong_loi: int = 4_812) -> str:
    rng = random.Random(17)
    dong = ["txn_id,sold_on,category,amount_vnd"]  # dòng 1 là tiêu đề
    for i in range(2, so_dong + 1):
        if i == dong_loi:
            ngay = "2026-02-31"
        else:
            ngay = f"2026-02-{rng.randint(1, 28):02d}"
        tien = rng.randrange(5_000, 200_000, 1_000)
        dong.append(f"H17-{i:05d},{ngay},Sách,{tien}")
    return "\n".join(dong) + "\n"
