"""Dữ liệu giao dịch giả lập của Hoa Mai và ba phiên bản hàm báo cáo (chậm, nhanh, numpy).

Mỗi dòng: "ma_gd,cua_hang,ngay,ma_hang,so_luong,don_gia" (tiền VND là số nguyên).
Dữ liệu có ~2% dòng nhập trùng (cùng ma_gd), như sự cố ở Phần 1."""
from __future__ import annotations

import random
from collections import defaultdict
from datetime import datetime
from functools import cache

SAN_PHAM = [(f"SP{i:04d}", f"Mặt hàng {i}", 3_000 + 500 * (i % 40)) for i in range(800)]


def sinh_du_lieu(n: int, seed: int = 2026) -> list[str]:
    rng = random.Random(seed)
    dong: list[str] = []
    for i in range(n):
        if dong and rng.random() < 0.02:
            dong.append(dong[rng.randrange(len(dong))])        # nhập trùng
            continue
        ma, _ten, gia = SAN_PHAM[rng.randrange(len(SAN_PHAM))]
        ngay = f"2026-09-{rng.randint(1, 30):02d}"
        dong.append(f"GD{i:07d},{rng.randint(1, 38)},{ngay},{ma},{rng.randint(1, 5)},{gia}")
    return dong


type BaoCao = dict[tuple[int, str], int]   # (cửa hàng, "2026-09-dd") -> doanh thu


# ---------- Phiên bản 1: viết "tự nhiên", chưa từng đo ----------
def tim_san_pham(ma: str) -> tuple[str, str, int]:
    for sp in SAN_PHAM:                      # O(số sản phẩm) mỗi lần gọi
        if sp[0] == ma:
            return sp
    raise KeyError(ma)


def bao_cao_cham(dong: list[str]) -> BaoCao:
    da_thay: list[str] = []
    kq: BaoCao = defaultdict(int)
    for d in dong:
        ma_gd, ch, ngay, ma_sp, sl, _gia = d.split(",")
        if ma_gd in da_thay:                 # O(n) mỗi dòng -> O(n²) cả hàm
            continue
        da_thay.append(ma_gd)
        thoi_diem = datetime.strptime(ngay, "%Y-%m-%d")
        gia = tim_san_pham(ma_sp)[2]
        kq[(int(ch), thoi_diem.strftime("%Y-%m-%d"))] += int(sl) * gia
    return dict(kq)


# ---------- Phiên bản 2: đúng cấu trúc dữ liệu, bớt việc thừa ----------
GIA_THEO_MA = {ma: gia for ma, _ten, gia in SAN_PHAM}   # tra O(1)


@cache
def chuan_hoa_ngay(ngay: str) -> str:
    """Chỉ 30 ngày khác nhau: kiểm tra một lần mỗi ngày rồi nhớ lại."""
    return datetime.strptime(ngay, "%Y-%m-%d").strftime("%Y-%m-%d")


def bao_cao_nhanh(dong: list[str]) -> BaoCao:
    da_thay: set[str] = set()
    kq: BaoCao = defaultdict(int)
    for d in dong:
        ma_gd, ch, ngay, ma_sp, sl, _gia = d.split(",")
        if ma_gd in da_thay:                 # O(1) trung bình
            continue
        da_thay.add(ma_gd)
        kq[(int(ch), chuan_hoa_ngay(ngay))] += int(sl) * GIA_THEO_MA[ma_sp]
    return dict(kq)


# ---------- Phiên bản 3: cột numpy, cộng dồn bằng bincount ----------
def sang_cot(dong: list[str]):  # -> tuple[np.ndarray, ...]
    """Phân tích một lần thành các cột số; phần này vẫn là Python thuần."""
    import numpy as np
    da_thay: set[str] = set()
    ch, ngay, tien = [], [], []
    for d in dong:
        ma_gd, c, n, ma_sp, sl, _ = d.split(",")
        if ma_gd in da_thay:
            continue
        da_thay.add(ma_gd)
        ch.append(int(c)); ngay.append(int(n[8:10])); tien.append(int(sl) * GIA_THEO_MA[ma_sp])
    return (np.array(ch, dtype=np.int64), np.array(ngay, dtype=np.int64),
            np.array(tien, dtype=np.int64))


def bao_cao_numpy(ch, ngay, tien) -> BaoCao:
    import numpy as np
    khoa = ch * 31 + ngay                                    # gộp (cửa hàng, ngày) thành 1 số
    tong = np.bincount(khoa, weights=tien, minlength=39 * 31)  # float64: chính xác tới 2**53
    co = np.nonzero(tong)[0]
    return {(int(k // 31), f"2026-09-{int(k % 31):02d}"): int(tong[k]) for k in co}
