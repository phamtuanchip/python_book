"""Profiling theo vết (tracing) bằng profiling.tracing (tên mới của cProfile, PEP 799)
+ pstats: tìm hàm tốn thời gian trong báo cáo 'viết tự nhiên', rồi sửa đúng chỗ."""
from __future__ import annotations

import pstats
import time

import profiling.tracing                   # từ Python 3.15; trước đó: import cProfile

from _bao_cao_hoa_mai import bao_cao_cham, bao_cao_nhanh, sinh_du_lieu

DONG = sinh_du_lieu(8_000)


def ten_ham(khoa: tuple[str, int, str]) -> str:
    return khoa[2]


if __name__ == "__main__":
    prof = profiling.tracing.Profile()
    with prof:                              # Profile là context manager: enable()/disable()
        kq_cham = bao_cao_cham(DONG)

    st = pstats.Stats(prof)
    st.sort_stats(pstats.SortKey.TIME)      # tottime: thời gian trong CHÍNH hàm đó
    xep_hang = [ten_ham(k) for k in st.fcn_list]   # type: ignore[attr-defined]
    print("Hàm có tottime lớn nhất:", xep_hang[0])
    print("tim_san_pham và _strptime nằm trong top 5:",
          {"tim_san_pham", "_strptime"} <= set(xep_hang[:5]))

    bang = st.stats                         # type: ignore[attr-defined]
    so_lan = {k[2]: v[1] for k, v in bang.items()}       # v = (cc, nc, tt, ct, callers)
    for ten in ("bao_cao_cham", "tim_san_pham", "_strptime"):
        print(f"  {ten:<14} được gọi {so_lan[ten]:>5} lần")
    tong = st.total_tt                      # type: ignore[attr-defined]
    rieng = next(v[2] for k, v in bang.items() if k[2] == "bao_cao_cham")
    print("Hơn nửa thời gian nằm trong thân bao_cao_cham (không phải hàm con):", rieng / tong > 0.5)

    t0 = time.perf_counter(); bao_cao_cham(DONG); t_cham = time.perf_counter() - t0
    t0 = time.perf_counter(); kq_nhanh = bao_cao_nhanh(DONG); t_nhanh = time.perf_counter() - t0
    print("Bản sửa cho đúng kết quả cũ:", kq_nhanh == kq_cham)
    print("Bản sửa nhanh hơn ít nhất 20 lần (8.000 dòng):", t_cham / t_nhanh >= 20)
